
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

	class Coords {
		+int x
		+int y
	}


    Piece <|-- Straight
    Piece <|-- Left
    Piece <|-- Right

    class Piece {
        +Piece(startPoint: Coords, endpoint : Coords, pos: Coords, startRotation: int, relativeRotation: int, size: Coords)

		+Coords startPoint
		+Coords endPoint
        +Coords pos
		+Coords size 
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
