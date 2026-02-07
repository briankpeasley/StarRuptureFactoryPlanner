```mermaid
graph TD
    N0["🎯 Sink<br/>Rotor<br/>1.00/6s"]
    N1["🏭 Fabricator<br/>Rotor<br/>×1"]
    N1 -->|1.00/6s| N0
    N2["🏭 Fabricator<br/>TitaniumRod<br/>×1"]
    N2 -->|2.00/6s| N1
    N3["📦 Storage<br/>TitaniumRod"]
    N2 -->|1.00/6s| N3
    N4["🏭 Smelter<br/>TitaniumBar<br/>×1"]
    N4 -->|3.00/6s| N2
    N5["📦 Storage<br/>TitaniumBar"]
    N4 -->|3.00/6s| N5
    N6["🏭 Drill<br/>TitaniumOre<br/>×1"]
    N6 -->|6.00/6s| N4
    N7["🏭 Fabricator<br/>WolframWire<br/>×1"]
    N7 -->|2.00/6s| N1
    N8["📦 Storage<br/>WolframWire"]
    N7 -->|1.00/6s| N8
    N9["🏭 Smelter<br/>WolframBar<br/>×1"]
    N9 -->|1.50/6s| N7
    N10["📦 Storage<br/>WolframBar"]
    N9 -->|4.50/6s| N10
    N11["🏭 Drill<br/>WolframOre<br/>×1"]
    N11 -->|6.00/6s| N9
```