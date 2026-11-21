Class diagram in PlantUML

```mermaid
%%{init: {
  "theme": "dark",
  "themeVariables": {
    "primaryColor": "#263238",
    "primaryTextColor": "#ffffff",
    "primaryBorderColor": "#90caf9",
    "lineColor": "#b0bec5",
    "secondaryColor": "#37474f",
    "tertiaryColor": "#455a64",
    "classText": "#ffffff"
  }
}}%%

classDiagram

    Piece <|-- Straight
    Piece <|-- Left
    Piece <|-- Right

    class Piece {
        +Piece(startPoint: Point, endpoint : Point, pos: Point, startRotation: int, relativeRotation: int, size: Point)

        +Point startPoint
        +Point endPoint
        +Point pos
        +Point size 
        +int rotation
        
        +draw() void
    }

    class Straight {
        +draw() void
    }

    class Left {
        +draw() void
    }

    class Right {
        +draw() void
    }

```