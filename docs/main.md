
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
    direction TB

    class Cell {
        <<NamedTuple>>
        +int x
        +int y
    }

    class Point {
        <<NamedTuple>>
        +int x
        +int y
    }

    class Piece {
        +Point start_point
        +Point end_point
        +Point corner_pos
        +int start_rotation
        +int end_rotation
        +int relative_rotation
        +int rotation
        +Point relative_size
        +Point size
        +set~Cell~ cells
        +calculate_size()
        +calculate_cells()
        +distance_from_middle(point: Point) float
        +draw(surface: Surface)
    }

    class Straight {
        +Path IMAGE_PATH$
        +tuple IMAGE_SIZE$
        +ROAD_WIDTH$
        +set_corner_pos()
        +set_end_point()
        +calculate_size()
        +calculate_cells()
        +draw(surface: Surface)
    }

    class FullRight {
        +Path IMAGE_PATH$
        +tuple IMAGE_SIZE$
        +int ROAD_WIDTH$
        +set_corner_pos()
        +set_end_point()
        +calculate_size()
        +calculate_cells()
        +draw(surface: Surface)
    }

    class FullLeft {
        +Path IMAGE_PATH$
        +tuple IMAGE_SIZE$
        +int ROAD_WIDTH$
        +set_corner_pos()
        +set_end_point()
        +calculate_size()
        +calculate_cells()
        +draw(surface: Surface)
    }

    class TrackUtils {
        <<module functions>>
        +to_screen(v: int) int
        +load_piece_image(path, rotation, size) Surface
        +is_inside_screen(piece: Piece) bool
        +generate_track(first_piece: Piece, length: int) list~Piece~
    }

    Piece <|-- Straight
    Piece <|-- FullRight
    Piece <|-- FullLeft

    Piece "1" *-- "many" Cell : cells
    Piece "1" *-- "3" Point : start, end, corner
    TrackUtils ..> Piece : creates / validates
    Straight ..> TrackUtils : load_piece_image
    FullRight ..> TrackUtils : load_piece_image
    FullLeft ..> TrackUtils : load_piece_image
```
