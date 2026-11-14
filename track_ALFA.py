import pygame


class Boundary:
    def __init__(self, x, y):
        self.x = x
        self.y = y


class Piece:
    def __init__(self, xpos, ypos, rotation, xsize, ysize):
        self.xpos = xpos
        self.ypos = ypos
        self.rotation = rotation
        self.xsize = xsize
        self.ysize = ysize
        

        if rotation not in [0, 90, 180, 270]:
            print("invalid rotation = ", rotation)
            raise ValueError("Rotation must be 0, 90, 180, or 270 degrees.")


class Straight(Piece):
    def __init__(self, xpos, ypos, rotation, xsize = 50, ysize = 200):
        super().__init__(xpos, ypos, rotation, xsize, ysize)

    def draw(self):
        if self.rotation in [0, 180]:
            pygame.draw.rect(screen, (0, 0, 0), (self.xpos, self.ypos, self.xsize, self.ysize))


def main():
    pygame.init()

    lim = Boundary(0, 0)

    pieces = []

    new_piece_str = input("Enter the piece type (straight): ")
    while new_piece_str != "0":
        if new_piece_str not in ["straight"]:
            raise ValueError("Invalid piece type. Please enter 'straight' or '0' to exit.")
        xpos = int(input("Enter the x position: "))
        ypos = int(input("Enter the y position: "))
        rotation = int(input("Enter the rotation (0, 90, 180, 270): "))

        if new_piece_str == "straight":
            piece = Straight(xpos, ypos, rotation)
            pieces.append(piece)

        print("Added piece:", new_piece_str, "at position (", xpos, ",", ypos, ") with rotation", rotation)

        lim.x += piece.xsize
        lim.y += piece.ysize

        print("Current boundary limits: x =", lim.x, ", y =", lim.y)

        new_piece_str = input("Enter the piece type (straight): ")


    lim.x += 200
    lim.y += 200

    global screen
    screen = pygame.display.set_mode((lim.x, lim.y))
    pygame.display.set_caption("Track Pieces")

    screen.fill((255, 255, 255))  # Clear the screen with white
            

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        for piece in pieces:
            piece.draw()  # Call the draw method for each piece

        
        pygame.display.flip()  # Update the display

    pygame.quit()


if __name__ == "__main__":
    main()
