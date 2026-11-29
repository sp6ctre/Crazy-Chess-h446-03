"""
this is responsible for storing all info about the chess games current state. it will be responsible
for determining the valid moves at the current state. it will also have the move log to keep track of moves
"""


class GameState():
    def __init__(self):
        # board is 8x8 grid 2d list
        # first character 'b' or 'w' represent colours of pieces
        # second character 'K', 'Q', 'R', 'B', 'N' or 'P'
        # "--" to represent empty spaces as strings
        self.board = [
            ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
            ["bp", "bp", "bp", "bp", "bp", "bp", "bp", "bp"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["wp", "wp", "wp", "wp", "wp", "wp", "wp", "wp"],
            ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]]

        self.moveFunctions = {'p': self.getPawnMoves, 'R': self.getRookMoves, 'N': self.getKnightMoves,
                              'B': self.getBishopMoves, 'Q': self.getQueenMoves, 'K': self.getKingMoves}
        # a dictionary that maps the piece type to its move function,
        # which are designed to calculate the possible moves for each piece

        self.whiteToMove = True
        # to keep track of whose turn it is
        self.moveLog = []
        # to store the moved made in the game and is also used to undo moves
        self.whiteKingLocation = (7, 4)
        self.blackKingLocation = (0, 4)
        # keeps track of locations where the kings are on the board to check for check and checkmate
        self.checkMate = False
        self.staleMate = False
        # to know whether the game has reached checkmate or stalemate
        self.enpassantPossible = ()
        self.currentCastleRights = castleRights(True,True,True,True)
        self.castleRightLog =[castleRights(self.currentCastleRights.wks,self.currentCastleRights.bks,
                                           self.currentCastleRights.wqs, self.currentCastleRights.bqs)]

    '''
    takes a move as a parameter and executes it
    '''
    def makeMove(self, move):
        self.board[move.startRow][move.startCol] = "--"  # removes the piece from its starting position
        self.board[move.endRow][move.endCol] = move.pieceMoved  # places the piece that was moved to the new location
        self.moveLog.append(move)  # logs the move to history so can be undone later
        self.whiteToMove = not self.whiteToMove  # swaps user turns

        if move.pieceMoved == 'wK':
            self.whiteKingLocation = (move.endRow, move.endCol)
        elif move.pieceMoved == 'bK':
            self.blackKingLocation = (move.endRow, move.endCol)
        # updates king location if it is moved

        # pawn promotion
        if move.isPawnPromotion:
            self.board[move.endRow][move.endCol] = move.pieceMoved[0] + 'Q'
        # enpassant
        if move.isEnpassantMove:
            self.board[move.startRow][move.endCol] = '--'  # capturing the pawn

        # update enpassant possible variable
        if move.pieceMoved[1] == 'p' and abs(move.startRow - move.endRow) == 2:
            self.enpassantPossible = ((move.startRow + move.endRow) // 2, move.startCol)
        else:
            self.enpassantPossible = ()

        # castle move
        if move.isCastleMove:
            if move.endCol - move.startCol == 2:  # king side castle
                self.board[move.endRow][move.endCol -1 ] = self.board[move.endRow][move.endCol + 1]
                self.board[move.endRow][move.endCol +1] = '--'  # erase rook
            else:  # queen side castle
                self.board[move.endRow][move.endCol +1] = self.board[move.endRow][move.endCol - 2]  # moves the rook
                self.board[move.endRow][move.endCol -2] = '--'

        # update castling rights
        self.updateCastleRights(move)
        self.castleRightLog.append(castleRights(self.currentCastleRights.wks, self.currentCastleRights.bks,
                                            self.currentCastleRights.wqs, self.currentCastleRights.bqs))

    '''
    undo the last move
    '''

    def undoMove(self):
        if len(self.moveLog) != 0:  # ensures that there is a move to undo
            move = self.moveLog.pop()  # retrieves and removes the last move from the moveLog list
            self.board[move.startRow][move.startCol] = move.pieceMoved  # places the piece back to its starting position
            self.board[move.endRow][move.endCol] = move.pieceCaptured
            # restores any piece that was captured during the last move
            self.whiteToMove = not self.whiteToMove  # swaps user turns

            if move.pieceMoved == 'wK':
                self.whiteKingLocation = (move.startRow, move.startCol)
            elif move.pieceMoved == 'bK':
                self.blackKingLocation = (move.startRow, move.startCol)
            # updates king location if it is moved

            # undo enpassant move
            if move.isEnpassantMove:
                self.board[move.endRow][move.endCol] = '--'
                self.board[move.startRow][move.endCol] = move.pieceCaptured
                self.enpassantPossible = (move.endRow, move.endCol)
            # undo a 2 square pawn advance
            if move.pieceMoved[1] == 'p' and abs(move.startRow - move.endRow) == 2:
                self.enpassantPossible = ()
            # undo castling rights
            self.currentCastleRights = self.castleRightLog[-1]
            # set the current castle rights to the last one in the list
            self.castleRightLog.pop()  # gets rid of new castle rights from the move we are undoing

            # undo castle move
            if move.isCastleMove:
                if move.endCol - move.startCol == 2:
                    self.board[move.endRow][move.endCol+1] = self.board[move.endRow][move.endCol-1]
                    # moves the rook back
                    self.board[move.endRow][move.endCol-1] = '--'  # erase the old rook
                else:
                    self.board[move.endRow][move.endCol-2] = self.board[move.endRow][move.endCol+1]
                    self.board[move.endRow][move.endCol+1] = '--'

    '''
    updating castle rights - whenever it is a rook or a king move
    '''
    def updateCastleRights(self,move):
       if move.pieceMoved == 'wK':
           self.currentCastleRights.wks = False
           self.currentCastleRights.wqs = False
       elif move.pieceMoved == 'bK':
            self.currentCastleRights.bks = False
            self.currentCastleRights.bqs = False
       elif move.pieceMoved == 'wR':
            if move.startRow == 7:
                if move.startCol == 0:  # left rook
                    self.currentCastleRights.wqs = False
                elif move.startCol == 7:  # right rook
                    self.currentCastleRights.wks = False
       elif move.pieceMoved == 'bR':
            if move.startRow == 0:
                if move.startCol == 0:  # left rook
                    self.currentCastleRights.bqs = False
                elif move.startCol == 7:  # right rook
                    self.currentCastleRights.bks = False

    '''
    all moves considering checks
    '''
    def getValidMoves(self):
        for log in self.castleRightLog:
            print(log.wks, log.wqs, log.bks, log.bqs, end =", ")
        print()
        tempEnpassantPossible = self.enpassantPossible
        tempCastleRights = castleRights(self.currentCastleRights.wks, self.currentCastleRights.bks,
                                        self.currentCastleRights.wqs, self.currentCastleRights.bqs)
        moves = self.getAllPossibleMoves()  # generate all possible moves
        if self.whiteToMove:
            self.getCastleMoves(self.whiteKingLocation[0], self.whiteKingLocation[1], moves)
        else:
            self.getCastleMoves(self.blackKingLocation[0], self.blackKingLocation[1], moves)
        for i in range(len(moves)-1, -1, -1):  # for each move, make the move
            self.makeMove(moves[i])  # executes the move
            # generate all opponents moves, for each of the opponents moves
            # see if they attack your king
            oppMoves = self.getAllPossibleMoves()  # refreshes the possible moves for the opponent player
            self.whiteToMove = not self.whiteToMove  # swaps user turns
            if self.inCheck():  # checks if after the move, the current player's king is in a check state
                moves.remove(moves[i])  # if king is under attack it is not a valid moves
            self.whiteToMove = not self.whiteToMove  # swaps user turns
            self.undoMove()  # undoes the move made before moving to next move in the for-loop

        if len(moves) == 0:  # checks if it's in either checkmate or stalemate
            if self.inCheck():
                self.checkMate = True
            else:
                self.staleMate = True
        else:
            self.checkMate = False
            self.staleMate = False

        self.enpassantPossible = tempEnpassantPossible
        self.currentCastleRights = tempCastleRights
        return moves  # returns the valid moves

    '''
    determines if the current player is in check
    '''
    def inCheck(self):
        if self.whiteToMove:
            return self.squareUnderAttack(self.whiteKingLocation[0], self.whiteKingLocation[1])
        else:
            return self.squareUnderAttack(self.blackKingLocation[0], self.blackKingLocation[1])

    '''
    determine if the enemy can attack the square r, c
    '''
    def squareUnderAttack(self, r, c):
        self.whiteToMove = not self.whiteToMove  # swaps user turns
        oppMoves = self.getAllPossibleMoves()  # gets all possible moves for the current user
        self.whiteToMove = not self.whiteToMove # switches back to the original player
        for move in oppMoves:  # cycles through each of the opponents possible moves
            if move.endRow == r and move.endCol == c:
                # checks each of the opponent's moves to see if the end position is the same as the square being checked
                return True
            # if any of the opponents possible moves result in a check then it will indicate that there is a square
            # under attack
        return False

    '''
    all moves without considering checks
    '''
    def getAllPossibleMoves(self):
        moves = []  # stores all the possible moves
        for r in range(len(self.board)):  # goes through each row on the chess board.
            for c in range(len(self.board[r])):  # goes through each column in the current row
                turn = self.board[r][c][0]  # retrieves the color of the piece on the square
                if (turn == 'w' and self.whiteToMove) or (turn == 'b' and not self.whiteToMove):
                    # checks if the piece on the square belongs to the current player
                    piece = self.board[r][c][1]
                    # if the piece belongs to the current player, this line gets the piece's identity
                    self.moveFunctions[piece](r, c, moves)
                    # calls the corresponding function to calculate all possible moves
                    # for the given piece and adds those moves to the moves list
        return moves

    '''
    get all the pawn moves for the pawn located at the row+col and adds these moves to the list
    '''
    def getPawnMoves(self, r, c, moves):
        if self.whiteToMove:  # white pawn moves
            if r > 0 and self.board[r - 1][c] == "--":  # 1 square pawn advance
                moves.append(Move((r, c), (r - 1, c), self.board))
                if r == 6 and self.board[r - 2][c] == "--":  # 2 square pawn advance
                    moves.append(Move((r, c), (r - 2, c), self.board))
            # captures
            if c - 1 >= 0 and r > 0 and self.board[r - 1][c - 1][0] == 'b':  # enemy to capture diagonally left
                moves.append(Move((r, c), (r - 1, c - 1), self.board))
            elif (r-1, c-1) == self.enpassantPossible:
                moves.append(Move((r, c), (r - 1, c - 1), self.board, isEnpassantMove=True))
                
            if c + 1 <= 7 and r > 0 and self.board[r - 1][c + 1][0] == 'b':  # enemy to capture diagonally right
                moves.append(Move((r, c), (r - 1, c + 1), self.board))
            elif (r - 1, c + 1) == self.enpassantPossible:
                moves.append(Move((r, c), (r - 1, c + 1), self.board, isEnpassantMove=True))

        else:  # black pawn moves
            if r < len(self.board) - 1 and self.board[r + 1][c] == "--":  # 1 square pawn advance
                moves.append(Move((r, c), (r + 1, c), self.board))
                if r == 1 and self.board[r + 2][c] == "--":  # 2 square pawn advance
                    moves.append(Move((r, c), (r + 2, c), self.board))
            # captures
            if c - 1 >= 0 and r < 7 and self.board[r + 1][c - 1][0] == 'w':  # enemy to capture diagonally left
                moves.append(Move((r, c), (r + 1, c - 1), self.board))
            elif (r + 1, c - 1) == self.enpassantPossible:
                moves.append(Move((r, c), (r + 1, c - 1), self.board, isEnpassantMove=True))

            if c + 1 <= 7 and r < 7 and self.board[r + 1][c + 1][0] == 'w':  # enemy to capture diagonally right
                moves.append(Move((r, c), (r + 1, c + 1), self.board))
            elif (r + 1, c + 1) == self.enpassantPossible:
                moves.append(Move((r, c), (r + 1, c + 1), self.board, isEnpassantMove=True))

    '''
    get all the rook moves for the rook at row, col and add these to the list of moves
    '''
    def getRookMoves(self, r, c, moves):
        directions = ((-1, 0), (0, -1), (1, 0), (0, 1))
        #  tuple representing the four directions (up, left, down, right) a rook can move in.
        enemyColor = "b" if self.whiteToMove else "w"
        # determines the color of the enemy pieces based on who's turn it is
        for d in directions:
            for i in range(1, 8):  # rook can move max of 7 squares
                endRow = r + d[0] * i
                endCol = c + d[1] * i
                if 0 <= endRow < 8 and 0 <= endCol < 8:
                    # checks whether the end square lies within the boundaries of the board.
                    endPiece = self.board[endRow][endCol]
                    # If the square is within the board, it checks the piece located at that square.
                    if endPiece == "--":
                        moves.append(Move((r, c), (endRow, endCol), self.board))
                        # If the end square is empty, the rook can move there,
                        # so a corresponding Move object is created and added to the moves list
                    elif endPiece[0] == enemyColor:  # enemy piece is valid and break
                        moves.append(Move((r, c), (endRow, endCol), self.board))
                        # If the end square is not empty and contains an enemy piece, the rook can capture it
                        # a Move object representing this capturing move is created and added to the moves list
                        break
                    else:  # friendly piece so break loop
                        break
                else:  # off board, so break the loop
                    break

    '''
    get all the knight moves for the rook at row, col and add these to the list of moves
    '''
    def getKnightMoves(self, r, c, moves):
        knightMoves = ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1))
        # defines possible knight moves in terms of changes in row and column indices
        allyColour = "w" if self.whiteToMove else "b"  # determines the color of the currently moving player
        for x in knightMoves:
            endRow = r + x[0]
            endCol = c + x[1]
            if 0 <= endRow < 8 and 0 <= endCol < 8: # checks if the move is within the bounds of the board
                endPiece = self.board[endRow][endCol]
                if endPiece[0] != allyColour:
                    # a knight cannot move to a square occupied by a friendly piece
                    # but can move to a square occupied by an opponent's piece
                    moves.append(Move((r, c), (endRow, endCol), self.board))
                    #  If the end square is within the board and not occupied by an ally piece,
                    #  the move is valid and added to the moves list

    '''
    get all the Queen moves for the rook at row, col and add these to the list of moves
    '''
    def getQueenMoves(self, r, c, moves):
        self.getRookMoves(r, c, moves)  # get all valid rook moves for a queen
        self.getBishopMoves(r, c, moves)  # get all valid bishop moves for a queen

    '''
    get all the Bishop moves for the rook at row, col and add these to the list of moves
    '''

    def getBishopMoves(self, r, c, moves):
        directions = ((-1, -1), (-1, 1), (1, -1), (1, 1))
        # defines possible knight moves in terms of changes in row and column indices
        enemyColour = "b" if self.whiteToMove else "w"  # determines the color of the currently moving player
        for d in directions:
            for i in range(1, 8):  # bishop can move a maximum of 7 squares in any direction
                endRow = r + d[0] * i
                endCol = c + d[1] * i
                # calculates potential move
                if 0 <= endRow < 8 and 0 <= endCol < 8:  # checks if the move is within the bounds of the board
                    endPiece = self.board[endRow][endCol]
                    if endPiece == "--":  # empty square is valid
                        moves.append(Move((r, c), (endRow, endCol), self.board))
                    elif endPiece[0] == enemyColour:  # enemy piece is valid and break
                        moves.append(Move((r, c), (endRow, endCol), self.board))
                        break  # can't move past this square
                    else:  # friendly piece so break loop
                        break  # can't move past this square
                else:  # off board, so break the loop
                    break

    '''
    get all the King moves for the rook at row, col and add these to the list of moves
    '''
    def getKingMoves(self, r, c, moves):
        kingMoves = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))
        # defines possible king moves in terms of changes in row and column indices
        allyColour = "w" if self.whiteToMove else "b" # determines the color of the currently moving player
        for i in range(8):  # process all 8 possible King moves
            endRow = r + kingMoves[i][0]   # calculate potential row after move
            endCol = c + kingMoves[i][1]   # calculate potential column after move
            if 0 <= endRow < 8 and 0 <= endCol < 8:   # check that destination is within board boundaries
                endPiece = self.board[endRow][endCol]  # get the piece at the destination square
                if endPiece[0] != allyColour:  # if the square is empty or contains an enemy piece
                    moves.append(Move((r, c), (endRow, endCol), self.board))  # Add this move to the list

    '''
    generates all valid castle moves for the king at (r,c) and adds these to the list of moves
    '''
    def getCastleMoves(self, r, c, moves):
        if self.squareUnderAttack(r,c):
            return
        if (self.whiteToMove and self.currentCastleRights.wks) or (not self.whiteToMove and self.currentCastleRights.bks):
            self.getKingsideCastleMoves(r, c, moves)
        if (self.whiteToMove and self.currentCastleRights.wqs) or (not self.whiteToMove and self.currentCastleRights.bqs):
            self.getQueenideCastleMoves(r, c, moves)

    def getKingsideCastleMoves(self, r, c, moves):
        if self.board[r][c+1] == '--' and self.board[r][c+2] == '--':
            if not self.squareUnderAttack(r, c+1) and not self.squareUnderAttack(r, c+2):
                moves.append(Move((r, c), (r, c+2), self.board, isCastleMove=True))


    def getQueenideCastleMoves(self, r, c, moves):
        if self.board[r][c - 1] == '--' and self.board[r][c - 2] == '--' and self.board[r][c - 3] == '--':
            if not self.squareUnderAttack(r, c - 1) and not self.squareUnderAttack(r, c - 2):
                moves.append(Move((r, c), (r, c - 2), self.board, isCastleMove=True))

class castleRights():
    def __init__(self, wks, bks, wqs, bqs):
        self.wks = wks
        self.bks = bks
        self.wqs = wqs
        self.bqs = bqs

class Move():
    # dictionaries to convert between standard chess notation and array indices
    ranksToRows = {"1": 7, "2": 6, "3": 5, "4": 4,
                   "5": 3, "6": 2, "7": 1, "8": 0}
    rowsToRanks = {v: k for k, v in ranksToRows.items()}
    filesToCols = {"a": 0, "b": 1, "c": 2, "d": 3,
                   "e": 4, "f": 5, "g": 6, "h": 7}
    colsToFiles = {v: k for k, v in filesToCols.items()}

    def __init__(self, startSq, endSq, board, isEnpassantMove=False, isCastleMove=False):
        # definitions for start and end squares; captures the moving and captured pieces
        self.startRow = startSq[0]
        self.startCol = startSq[1]
        self.endRow = endSq[0]
        self.endCol = endSq[1]
        self.pieceMoved = board[self.startRow][self.startCol]  # the piece that is moving
        self.pieceCaptured = board[self.endRow][self.endCol]  # the piece being captured, if there is any
        # PAWN PROMOTION
        self.isPawnPromotion = ((self.pieceMoved == "wp" and self.endRow == 0) or
                                (self.pieceMoved == "bp" and self.endRow == 7))
        # ENPASSANT
        self.isEnpassantMove = isEnpassantMove
        if self.isEnpassantMove:
            self.pieceCaptured = 'wp' if self.pieceCaptured == "bp" else 'bp'
        # CASTLE
        self.isCastleMove = isCastleMove
        self.moveID = self.startRow * 1000 + self.startCol * 100 + self.endRow * 10 + self.endCol
        # unique ID for each move

    '''
    overriding the equals method
    '''

    def __eq__(self, other):
        # overriding the equals method for the Move class
        if isinstance(other, Move):
            return self.moveID == other.moveID  # two moves are equal if their moveIDs are equal
        return False

    def getChessNotation(self):
        # converts move attributes to standard chess notation (e.g. a move from e2 to e4 is returned as 'e2e4')
        return self.getRankFile(self.startRow, self.startCol) + self.getRankFile(self.endRow, self.endCol)

    def getRankFile(self, r, c):
        # converts a position (row and column index) to standard chess rank and file notation
        return self.colsToFiles[c] + self.rowsToRanks[r]
