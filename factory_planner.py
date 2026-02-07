import json
import math
from typing import Dict, List, Set, Tuple
from collections import defaultdict

class FactoryPlanner:
    def __init__(self, recipes_file: str):
        with open(recipes_file, 'r') as f:
            data = json.load(f)
            self.recipes = {recipe['Item']: recipe for recipe in data['recipes']}
    
    def generate_mermaid(self, output_file: str) -> str:
        with open(output_file, 'r') as f:
            outputs = json.load(f)
        
        mermaid = ["graph TD"]
        self.node_counter = 0
        node_map = {}
        storage_nodes = {}
        
        def get_node_id() -> str:
            result = f"N{self.node_counter}"
            self.node_counter += 1
            return result
        
        def format_rate(count: float, clock: float) -> str:
            """Format rate as 'X per Y seconds' or 'X/s'"""
            if clock == 1:
                return f"{count:.2f}/s"
            else:
                return f"{count:.2f}/{clock:.0f}s"
        
        def get_or_create_storage(item: str) -> str:
            """Get or create a storage node for an item"""
            if item not in storage_nodes:
                storage_id = get_node_id()
                storage_nodes[item] = storage_id
                mermaid.append(f'    {storage_id}["📦 Storage<br/>{item}"]')
            return storage_nodes[item]
        
        def build_chain(item: str, count: float, clock: float, consumer_id: str, use_whole_factories: bool = True):
            if item not in self.recipes:
                # Raw resource
                if item not in node_map:
                    resource_id = get_node_id()
                    node_map[item] = resource_id
                    mermaid.append(f'    {resource_id}["⛏️ {item}<br/>Raw Resource"]')
                else:
                    resource_id = node_map[item]
                mermaid.append(f'    {resource_id} -->|{format_rate(count, clock)}| {consumer_id}')
                return
            
            recipe = self.recipes[item]
            
            # Calculate how many factories needed
            # We need 'count' items every 'clock' seconds
            rate_needed = count / clock  # items per second
            # Each factory produces recipe['Output'] items every recipe['Clock'] seconds
            rate_per_factory = recipe['Output'] / recipe['Clock']  # items per second
            num_factories = rate_needed / rate_per_factory
            
            # Use whole factories or fractional
            if use_whole_factories:
                num_factories_actual = math.ceil(num_factories)
            else:
                num_factories_actual = num_factories
            
            # Calculate actual production with the number of factories we're using
            actual_production_rate = num_factories_actual * rate_per_factory  # items per second
            actual_production_count = actual_production_rate * clock  # items per clock period
            
            # Calculate excess
            excess_count = actual_production_count - count
            
            # Create factory node
            factory_id = get_node_id()
            if use_whole_factories:
                mermaid.append(f'    {factory_id}["🏭 {recipe["Factory"]}<br/>{item}<br/>×{int(num_factories_actual)}"]')
            else:
                mermaid.append(f'    {factory_id}["🏭 {recipe["Factory"]}<br/>{item}<br/>×{num_factories_actual:.2f}"]')
            
            mermaid.append(f'    {factory_id} -->|{format_rate(count, clock)}| {consumer_id}')
            
            # Route excess to storage if any
            if excess_count > 0.01:  # Only show if meaningful excess
                storage_id = get_or_create_storage(item)
                mermaid.append(f'    {factory_id} -->|{format_rate(excess_count, clock)}| {storage_id}')
            
            # Process inputs - calculate what's needed for actual production
            for input_item in recipe['Input']:
                # Input needed = (input per output) * (actual number of outputs produced)
                input_count = (input_item['Count'] / recipe['Output']) * actual_production_count
                build_chain(input_item['Item'], input_count, clock, factory_id, use_whole_factories)
        
        # Build the graph for each output
        for output in outputs['Items']:
            item = output['Item']
            count = output['Count']
            clock = output['Clock']
            
            # Add sink node
            sink_id = get_node_id()
            mermaid.append(f'    {sink_id}["🎯 Sink<br/>{item}<br/>{format_rate(count, clock)}"]')
            
            build_chain(item, count, clock, sink_id, use_whole_factories=True)
        
        return "\n".join(mermaid)

def main():
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python factory_planner.py <output.json>")
        print("\nExample output.json:")
        print('''{
    "Items": [
        {
            "Item": "WolframPowder",
            "Count": 3,
            "Clock": 2
        }
    ]
}''')
        sys.exit(1)
    
    try:
        planner = FactoryPlanner('recipes.json')
        mermaid_diagram = planner.generate_mermaid(sys.argv[1])
        
        print("\n=== Mermaid Diagram ===\n")
        print(mermaid_diagram)
        
        # Save to file with UTF-8 encoding
        with open('factory_plan.md', 'w', encoding='utf-8') as f:
            f.write("```mermaid\n")
            f.write(mermaid_diagram)
            f.write("\n```")
        
        print("\n\nDiagram saved to factory_plan.md")
        
    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON - {e}")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()