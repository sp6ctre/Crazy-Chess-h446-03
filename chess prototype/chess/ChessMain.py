
import pygame as p
import pygame
import os

import menu.Menu
from chess import ChessEngine

WIDTH = HEIGHT = 512  # the height and width of the game board in pixels
windowWidth = 1280  # the width of the window in pixels
windowHeight = 720  # the height of the window in pixels
dimensions = 8  # the number of squares per row/column
squareSize = int(HEIGHT // dimensions)  # the size of a single square on the game board in pixels
maxFPS = 60  # the maximum frames per second at which the game will run
images = {}   # an empty dictionary which will presumably be populated with image objects representing game pieces
XCoordinate = (windowWidth - WIDTH) // 2  # the horizontal position of the game board within the window
YCoordinate = (windowHeight - HEIGHT) // 2  # the vertical position of the game board within the window
'''
initializing a global dictionary of images
'''

def loadImages():
    pieces = ['wp', 'wR', 'wN', 'wB', 'wK', 'wQ', 'bp', 'bR', 'bN', 'bB', 'bK', 'bQ', ]   # list of all piece names
    for piece in pieces:
        img_path = os.path.dirname(os.path.abspath(__file__)) + "/images/" + piece + ".png"
        images[piece] = p.transform.scale(p.image.load(img_path), (squareSize, squareSize))
        # load the image, scale it to the size of a board square, and map to its name in the images dictionary

'''
main driver for code to handle user input and updating graphics
'''
def main():
    p.init()  # start Pygame
    screen = p.display.set_mode((windowWidth, windowHeight))  # create the game window
    clock = p.time.Clock()  # to control FPS
    screen.fill(p.Color('#302e2b'))  # fill screen with white
    gs = ChessEngine.GameState() # initialize a GameState object from the ChessEngine module for constructing game state
    validMoves = gs.getValidMoves()  # get the initial valid moves
    moveMade = False  # to track if a move was made
    p.display.set_caption("Crazy Chess")  # Setting window title
    animate = False  # flag for when to use animation
    loadImages()  # load chess piece images
    running = True
    sqSelected = ()  # no square is initially selected, keep track of the last click of the user, tuple
    playerClicks = []  # keeps track of player clicks
    gameOver = False

    while running:
        for e in p.event.get():
            if e.type == p.QUIT:  # if close button clicked, end the game
                running = False
            elif e.type == p.MOUSEBUTTONDOWN:
                if not gameOver:
                    location = p.mouse.get_pos()
                    adjusted_location = (location[0] - XCoordinate, location[1] - YCoordinate)
                    row = adjusted_location[1] // squareSize
                    col = adjusted_location[0] // squareSize
                    if sqSelected == (row, col):  # if player clicked already selected square, unselect it
                        sqSelected = ()
                        playerClicks = []
                    else:  # select the new square and add to player clicks
                        sqSelected = (row, col)
                        playerClicks.append(sqSelected)
                    if len(playerClicks) == 2:  # if player completes the move (two clicks)
                        move = ChessEngine.Move(playerClicks[0], playerClicks[1], gs.board)  # make a move object
                        for i in range(len(validMoves)):
                            if move == validMoves[i]:  # if move is valid
                                gs.makeMove(validMoves[i])  # make the move
                                moveMade = True  # a move has been made
                                animate = True
                                sqSelected = ()  # unselect the square
                                playerClicks = []  # reset player clicks
                        if not moveMade:
                            playerClicks = [sqSelected]
            elif e.type == p.KEYDOWN:  # if player clicked Z key, undo last move
                if e.key == p.K_z:
                    gs.undoMove()
                    moveMade = True
                    animate = False
                if e.key == p.K_r:  # reset the board when r is clicked
                    gs = ChessEngine.GameState()
                    validMoves = gs.getValidMoves()
                    sqSelected = ()
                    playerClicks = []
                    moveMade = False
                    animate = False
                    gameOver = False
                if e.key == p.K_m:
                    menu.Menu.mainMenu()


        if moveMade:  # if a move was made, calculate the new valid moves
            if animate:
                animateMove(gs.moveLog[-1], screen, gs.board, clock, gs)
            validMoves = gs.getValidMoves()
            moveMade = False
            animate = False

        drawGameState(screen, gs ,validMoves, sqSelected)  # draw the game state

        if gs.checkMate:
            gameOver = True
            if gs.whiteToMove:
                drawText(screen,'black wins by checkmate')
            else:
                drawText(screen,'white wins by checkmate')

        elif gs.staleMate:
            gameOver = True
            drawText(screen,'stalemate')

        clock.tick(maxFPS)  # limit the FPS
        p.display.flip()  # update the display

'''
highlights sqaure selected and moves for piece that was selected
'''
def highlightSquare(screen, gs, validmoves, sqSelected):
    if sqSelected != ():
        r, c = sqSelected
        if gs.board[r][c][0] == ('w' if gs.whiteToMove else 'b'):
            # highlight selected square
            s = p.Surface((squareSize, squareSize))
            s.set_alpha(100) # transparency value
            s.fill(p.Color('red'))
            screen.blit(s, (c * squareSize + XCoordinate, r * squareSize + YCoordinate))
            # highlight moves from that square
            s.fill(p.Color('yellow'))
            for move in validmoves:
                if move.startRow == r and move.startCol == c:
                    screen.blit(s, (move.endCol*squareSize+XCoordinate ,move.endRow*squareSize+ YCoordinate ))


'''
resposible for all the graphics within a current game state
'''

def drawGameState(screen, gs, validMoves, sqSelected):
    screen.fill(p.Color('#302e2b'))  # wipe out the entire game window to a blank/white state.
    drawBoard(screen)  # draw the chessboard on the screen.
    drawPieces(screen, gs.board)  # draw the chess pieces on the board.
    drawPlayerTurn(screen, gs)  # display or consider which player is to move this turn.
    drawNotations(screen, gs)  # display chess notations.
    drawLabels(screen)  # add any labels or annotations on screen.
    highlightSquare(screen, gs, validMoves, sqSelected)
def drawPlayerTurn(screen, gs):
    font = p.font.Font("images2/font.ttf", 20)
    if gs.whiteToMove:  # if it's white's turn
        text_object = font.render("White's Turn", True, p.Color("white"))
        # generate a white-colored 'White's Turn' image.
        screen.blit(text_object, p.Vector2(XCoordinate + WIDTH + 20, HEIGHT // 1))
        # draw this image on the screen to the right of the game board.
    else:  # if it's black's turn
        text_object = font.render("Black's Turn", True, p.Color("white"))
        # generate a white-colored 'white's Turn' image.
        screen.blit(text_object, p.Vector2(XCoordinate + WIDTH + 20, HEIGHT // 4))
        # draw this image on the screen to the right of the game board.


'''
draws the squares on the board
'''
def drawBoard(screen):
    global colors
    colors = [p.Color("blanchedalmond"), p.Color("olivedrab4")]
    # define the two colors for the squares on the board.
    for r in range(dimensions):  # iterate over each row.
        for c in range(dimensions):  # iterate over each column.
            color = colors[((r + c) % 2)]
            # determine the color of the square based on its position. This creates the checkerboard pattern.
            p.draw.rect(screen, color, p.Rect(c * squareSize + XCoordinate, r * squareSize + YCoordinate,
                                              squareSize, squareSize))
            # draw a square on the screen at the calculated position

'''
draw the pieces onto the board using the current GameState.board
'''

def drawPieces(screen, board):
    for r in range(dimensions):  # loop over each row.
        for c in range(dimensions):  # in each row, loop over each column.
            piece = board[r][c]  # access the piece that is at the position (r, c) on the board.
            if piece != "--":  # if there is a piece at that position (the string "--" signifies an empty space).
                screen.blit(images[piece],
                            p.Rect(c * squareSize + XCoordinate, r * squareSize + YCoordinate, squareSize, squareSize))
                # draw the respective piece image at the correct position on the screen.
def drawLabels(screen):
    letters = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']  # the labels for the columns
    numbers = ['8', '7', '6', '5', '4', '3', '2', '1']  # the labels for the rows

    font = p.font.Font("images2/font.ttf", 20)

    for i in range(8):  # loops over the indices
        l = font.render(letters[i], True, p.Color("white"))
        # generates a white-colored image object of the ith letter.
        n = font.render(numbers[i], True, p.Color("white"))
        # generates a white-colored image object of the ith number.

        screen.blit(l, p.Rect((i + 0.35) * squareSize + XCoordinate, YCoordinate + HEIGHT, squareSize, squareSize))
        # draw the letter to the right of the ith column.

        screen.blit(n, p.Rect(XCoordinate - 20, (i + 0.35) * squareSize + YCoordinate, squareSize, squareSize))
        # draw the number above the ith row.
def drawNotations(screen, gs):
    font = p.font.Font("images2/font.ttf", 20)
    for i, move in enumerate(gs.moveLog):  # loop over each move in the move log.
        notation = move.getChessNotation()  # retrieves the string notation of the move.
        text_object = font.render(notation, True,
                                  p.Color("white"))  # generate a white-colored image object of the notation text.
        screen.blit(text_object, p.Rect(10, 20 + (i * 20), 100, 100))
        # draw the text_image onto the screen at the calculated position

# Defines function to animate a chess move on the chess board.
def animateMove(move, screen, board, clock, gs):
    global colors  # Accessing the global colors variable.

    # Calculates the row and column differences of the move.
    dR = move.endRow - move.startRow
    dC = move.endCol - move.startCol

    framesPerSquare = 5  # Frames needed to move one square.
    # Total frame count required for the move animation.
    frameCount = (abs(dR) + abs(dC)) * framesPerSquare

    # Animation loop: loops for every frame.
    for frame in range(frameCount + 1):
        # Calculate intermediate (fractional) row and column positions.
        r, c = ((move.startRow + dR * frame / frameCount, move.startCol + dC * frame / frameCount))

        # Redraw the board and pieces.
        drawBoard(screen)
        drawPieces(screen, board)
        drawPlayerTurn(screen, gs)
        drawNotations(screen, gs)
        drawLabels(screen)

        # Erase the piece that moved from its ending square.
        color = colors[(move.endRow + move.endCol) % 2]
        endSquare = pygame.Rect(move.endCol * squareSize + XCoordinate, move.endRow * squareSize + YCoordinate,
                                squareSize, squareSize)
        pygame.draw.rect(screen, color, endSquare)

        # Draw the captured piece.
        if move.pieceCaptured != '--':
            if move.isEnpassantMove:
                enPassantRow = move.endRow + 1 if move.pieceCaptured[0] == 'b' else move.endRow -1
                endSquare = pygame.Rect(move.endCol * squareSize + XCoordinate, enPassantRow * squareSize + YCoordinate,
                                squareSize, squareSize)
            screen.blit(images[move.pieceCaptured], endSquare)

        # Draw the moving piece at its current position.
        screen.blit(images[move.pieceMoved], pygame.Rect(c * squareSize + XCoordinate,
                                                         r * squareSize + YCoordinate, squareSize, squareSize))

        pygame.display.flip() # Update the screen
        clock.tick(60)  # Limit the frames per second.


# Defines a function to draw text on the screen
def drawText(screen, text):
    # Set the font details for the text field.
    font = p.font.Font("images2/font.ttf", 20)
    # Creates a surface with the specified text. "True" indicates to enable anti-aliased text;
    # "p.Color("white")" is the color of the text.
    textObject = font.render(text, True, p.Color("white"))

    # Determines where the text will be placed.
    # (640, 0, WIDTH, HEIGHT) defines the position and size of the rectangle.
    # move(WIDTH/2 - textObject.get_width()/2, HEIGHT/2 - textObject.get_width()/2)
    # moves the rectangle's center to text center.
    textLocation = p.Rect(390, 0, WIDTH, HEIGHT).move(WIDTH / 2 - textObject.get_width() / 2,
                                                      HEIGHT / 2 - textObject.get_width() / 2)

    # Blit the text onto the screen at the specified location.
    screen.blit(textObject, textLocation)




if __name__ == "__main__":
    main()
