class GameState():
    """Stores the board, side to move, special rights, and position history."""
    def __init__(self):
        self.board = [
            ["bR","bN","bB","bQ","bK","bB","bN","bR"],
            ["bp","bp","bp","bp","bp","bp","bp","bp"],
            ["--","--","--","--","--","--","--","--"],
            ["--","--","--","--","--","--","--","--"],
            ["--","--","--","--","--","--","--","--"],
            ["--","--","--","--","--","--","--","--"],
            ["wp","wp","wp","wp","wp","wp","wp","wp"],
            ["wR","wN","wB","wQ","wK","wB","wN","wR"]
        ]
        self.moveFunctions = {"p" : self.getPawnMoves,"R": self.getRookMoves,"B": self.getBishopMoves,
                              "N" : self.getKnightMoves,"Q": self.getQueenMoves,"K": self.getKingMoves}
        self.WhiteToMove = True
        self.moveLog = []

        self.WhiteKingLocation = (7,4)
        self.BlackKingLocation = (0,4)

        self.inCheck = False
        self.pins = []
        self.checks = []
        self.pinMap = {}

        self.checkMate = False
        self.staleMate = False

        self.enPassantPossible = ()

        self.currentCastleRights = CastleRights(True,True,True,True)
        self.castleLog = [CastleRights(
            self.currentCastleRights.wks,
            self.currentCastleRights.wqs,
            self.currentCastleRights.bks,
            self.currentCastleRights.bqs)]
        
        self.positionHistory = []
        self.positionCounts = {}

        initialKey = self.getPositionKey()
        self.positionHistory.append(initialKey)
        self.positionCounts[initialKey] = 1

    def hasLegalEnPassant(self):
        if not self.enPassantPossible:
            return False
        epRow,epCol = self.enPassantPossible
        pawnRow = epRow - (-1 if self.WhiteToMove else 1)
        pawnColor = "w" if self.WhiteToMove else "b"
        enemyColor = "b" if pawnColor == "w" else "w"

        if not (0 <= pawnRow < 8):
            return False

        if self.board[pawnRow][epCol] != enemyColor + "p":
            return False

        for dc in (-1,1):
            startCol = epCol + dc

            if not(0 <= startCol <= 7):
                continue
            if self.board[pawnRow][startCol] != pawnColor + "p":
                continue
            pawn = self.board[pawnRow][startCol]
            captured = self.board[pawnRow][epCol]

            self.board[pawnRow][startCol] = "--"
            self.board[pawnRow][epCol] = "--"
            self.board[epRow][epCol] = pawn

            inCheck, _, _ = self.checkForPinsAndChecks()

            self.board[epRow][epCol] = "--"
            self.board[pawnRow][epCol] = captured
            self.board[pawnRow][startCol] = pawn

            if not inCheck:
                return True
        return False
    
    def getPositionKey(self):
        ep = self.enPassantPossible

        if ep and not self.hasLegalEnPassant():
            ep = ()
        return (
            tuple(tuple(row) for row in self.board),
            self.WhiteToMove,
            (self.currentCastleRights.wks,
            self.currentCastleRights.wqs,
            self.currentCastleRights.bks,
            self.currentCastleRights.bqs),
            ep
        )

    def isThreefoldRepetition(self):
        return self.positionCounts.get(self.positionHistory[-1], 0) >= 3

    def makeMove(self,move):
        move.prev_enPassant = self.enPassantPossible
        self.board[move.startRow][move.startCol] = "--"
        self.board[move.endRow][move.endCol] = move.pieceMoved
        self.moveLog.append(move)
        self.WhiteToMove = not self.WhiteToMove

        if move.pieceMoved == 'wK':
            self.WhiteKingLocation = (move.endRow,move.endCol)
        if move.pieceMoved == 'bK':
            self.BlackKingLocation = (move.endRow,move.endCol)

        if move.pieceMoved[1] == "p" and abs(move.startRow - move.endRow) == 2:
            self.enPassantPossible = ((move.startRow + move.endRow) // 2,move.endCol)
        else:
            self.enPassantPossible = ()

        if move.enPassant:
            self.board[move.startRow][move.endCol] = "--"

        if move.pawnPromotion:
            promotedPiece = "Q"
            self.board[move.endRow][move.endCol] = move.pieceMoved[0] + promotedPiece

        if move.castlemove:
            if move.endCol - move.startCol == 2:
                self.board[move.endRow][move.endCol -1] = self.board[move.endRow][7]
                self.board[move.endRow][7] = "--"
            else:
                self.board[move.endRow][move.endCol + 1] = self.board[move.endRow][0]
                self.board[move.endRow][0] = "--"

        self.updateCastleRights(move)
        self.castleLog.append(CastleRights(
            self.currentCastleRights.wks,
            self.currentCastleRights.wqs,
            self.currentCastleRights.bks,
            self.currentCastleRights.bqs))
        
        key = self.getPositionKey()
        self.positionHistory.append(key)
        self.positionCounts[key] = self.positionCounts.get(key, 0) + 1

    def undoMove(self):
        if len(self.moveLog) != 0:
            move = self.moveLog.pop()
            key = self.positionHistory.pop()
            
            self.positionCounts[key] -= 1

            if self.positionCounts[key] == 0:
                del self.positionCounts[key]

            self.board[move.startRow][move.startCol] = move.pieceMoved
            self.board[move.endRow][move.endCol] = move.pieceCaptured
            self.WhiteToMove = not self.WhiteToMove

            if move.pieceMoved == 'wK':
                self.WhiteKingLocation = (move.startRow,move.startCol)
            if move.pieceMoved == 'bK':
                self.BlackKingLocation = (move.startRow,move.startCol)

            self.enPassantPossible = move.prev_enPassant
            if move.enPassant:
                self.board[move.endRow][move.endCol] = "--"
                self.board[move.startRow][move.endCol] = move.pieceCaptured

            self.castleLog.pop()
            castleRights = self.castleLog[-1]
            self.currentCastleRights.wks = castleRights.wks
            self.currentCastleRights.bks = castleRights.bks
            self.currentCastleRights.wqs = castleRights.wqs
            self.currentCastleRights.bqs = castleRights.bqs

            if move.castlemove:
                if move.endCol - move.startCol == 2:
                    self.board[move.endRow][7] = self.board[move.endRow][move.endCol - 1]
                    self.board[move.endRow][move.endCol -1] = "--"
                else:
                    self.board[move.endRow][0] = self.board[move.endRow][move.endCol +1]
                    self.board[move.endRow][move.endCol +1] = "--"
        
        self.checkMate = False
        self.staleMate = False

    def updateCastleRights(self,move):
        if move.pieceMoved == "wK":
            self.currentCastleRights.wks = False
            self.currentCastleRights.wqs = False
        elif move.pieceMoved == "bK":
            self.currentCastleRights.bks = False
            self.currentCastleRights.bqs = False
        elif move.pieceMoved == "wR":
            if move.startRow == 7 and move.startCol == 0:
                self.currentCastleRights.wqs = False
            elif move.startRow == 7 and move.startCol == 7:
                self.currentCastleRights.wks = False
        elif move.pieceMoved == "bR":
            if move.startRow == 0 and move.startCol == 0:
                self.currentCastleRights.bqs = False
            elif move.startRow == 0 and move.startCol == 7:
                self.currentCastleRights.bks = False

        if move.pieceCaptured == "wR":
            if move.endRow == 7:
                if move.endCol == 0:
                    self.currentCastleRights.wqs = False
                elif move.endCol == 7:
                    self.currentCastleRights.wks = False
        elif move.pieceCaptured == "bR":
            if move.endRow == 0:
                if move.endCol == 0:
                    self.currentCastleRights.bqs = False
                elif move.endCol == 7:
                    self.currentCastleRights.bks = False
    
    def getCastleMoves(self,r,c,moves,allyColor):
        row = 7 if allyColor == "w" else 0
        if r != row or c != 4:
            return 
        if self.squareUnderAttack(r,c,allyColor):
            return 
        if (self.board[r][c] == "wK" and self.currentCastleRights.wks) or (self.board[r][c] == "bK" and self.currentCastleRights.bks):
            self.kingSideCastle(r,c,moves,allyColor)
        if (self.board[r][c] == "wK" and self.currentCastleRights.wqs) or (self.board[r][c] == "bK" and self.currentCastleRights.bqs):
            self.queenSideCastle(r,c,moves,allyColor)

    def kingSideCastle(self,r,c,moves,allyColor):
        if self.board[r][7] != allyColor + "R":
            return 
        if self.board[r][c+1] == "--" and self.board[r][c+2] == "--":
            if not (self.squareUnderAttack(r,c+1,allyColor) or self.squareUnderAttack(r,c+2,allyColor)):
                moves.append(Move((r,c),(r,c+2),self.board,castlemove=True))

    def queenSideCastle(self,r,c,moves,allyColor):
        if self.board[r][0] != allyColor + "R":
            return 
        if self.board[r][c-1] == "--" and self.board[r][c-2] == "--" and self.board[r][c-3] == "--":
            if not (self.squareUnderAttack(r,c-1,allyColor) or self.squareUnderAttack(r,c-2,allyColor)):
                moves.append(Move((r,c),(r,c-2),self.board,castlemove=True))

    
    def squareUnderAttack(self, r, c, allyColor):
        enemyColor = "b" if allyColor == "w" else "w"

        rookDirs = ((0,1), (1,0), (-1,0), (0,-1))
        bishopDirs = ((1,1), (1,-1), (-1,-1), (-1,1))

        for directions, straight in ((rookDirs, True), (bishopDirs, False)):
            for dr, dc in directions:
                for i in range(1, 8):
                    endRow = r + dr * i
                    endCol = c + dc * i

                    if not (0 <= endRow < 8 and 0 <= endCol < 8):
                        break

                    piece = self.board[endRow][endCol]

                    if piece == "--":
                        continue

                    if piece[0] == allyColor:
                        break

                    if piece[0] == enemyColor:
                        pieceType = piece[1]

                        if pieceType == "Q":
                            return True

                        if straight and pieceType == "R":
                            return True

                        if not straight and pieceType == "B":
                            return True

                        if i == 1 and pieceType == "K":
                            return True

                        if (i == 1 and pieceType == "p" and
                            ((enemyColor == "w" and dr == 1) or
                            (enemyColor == "b" and dr == -1))):
                            return True

                        break

        knightMoves = (
            (-2,-1), (-2,1), (2,1), (2,-1),
            (1,2), (1,-2), (-1,2), (-1,-2)
        )

        for dr, dc in knightMoves:
            endRow = r + dr
            endCol = c + dc

            if not (0 <= endRow < 8 and 0 <= endCol < 8):
                continue

            piece = self.board[endRow][endCol]

            if piece == enemyColor + "N":
                return True

        return False


    def getValidMoves(self):
        moves = []
        self.inCheck,self.pins,self.checks = self.checkForPinsAndChecks()
        self.pinMap = {(pin[0], pin[1]): (pin[2], pin[3]) for pin in self.pins}
        kingRow,kingCol = self.WhiteKingLocation if self.WhiteToMove else self.BlackKingLocation
        
        if self.inCheck:
            if len(self.checks) == 1:
                check = self.checks[0]
                checkRow,checkCol,dir_row,dir_col = check
                validSquares = [(checkRow,checkCol)]
                
                for i in range(1,8):
                    row,col = (kingRow + i*dir_row ,kingCol + i*dir_col)

                    if 0 <= row <= 7 and 0 <= col <= 7:
                        validSquares.append((row,col))
                        if (row,col) == (checkRow,checkCol):
                            break
                    else:
                        break
                    
                moves = self.getAllPossibleMoves()
                validMoves = []
                for move in moves:
                    if move.pieceMoved[1] == "K":
                        validMoves.append(move)
                    elif (move.endRow,move.endCol) in validSquares:
                        validMoves.append(move)
                    elif move.enPassant and (move.startRow,move.endCol) == (checkRow,checkCol):
                        validMoves.append(move)
                moves = validMoves
                
            else:
                self.pins = []
                self.getKingMoves(kingRow,kingCol,moves)
        else:
            moves = self.getAllPossibleMoves()

        if len(moves) == 0:
                self.checkMate = self.inCheck
                self.staleMate = not self.inCheck
        else:
            self.checkMate = self.staleMate = False

        return moves

    def checkForPinsAndChecks(self):
        pins = []
        checks = []
        inCheck = False

        if self.WhiteToMove:
            allyColor = "w"
            enemyColor = "b"
            startRow,startCol = self.WhiteKingLocation
        else:
            allyColor = "b"
            enemyColor = "w"
            startRow,startCol = self.BlackKingLocation
        
        directions = [(-1,0),(0,-1),(1,0),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]

        for j in range(len(directions)):
            possiblePin = ()
            for i in range(1,8):
                endRow = startRow + directions[j][0]*i
                endCol = startCol + directions[j][1]*i

                if 0 <= endRow <= 7 and 0 <= endCol <= 7:
                    endPiece = self.board[endRow][endCol]
                    if endPiece[0] == allyColor and endPiece[1] != "K":
                        if possiblePin == ():
                            possiblePin = (endRow,endCol,directions[j][0],directions[j][1])
                        else:
                            break
                    elif endPiece[0] == enemyColor:
                        type = endPiece[1]
                        if (0 <= j <= 3 and type == "R") or (4 <= j <= 7 and type == "B") or (type == "Q") or (i == 1 and type == "K") or (i == 1 and type == "p" and ((enemyColor == "w" and 6 <= j <= 7) or (enemyColor == "b" and 4 <= j <= 5))):
                            if possiblePin == ():
                                inCheck = True
                                checks.append((endRow,endCol,directions[j][0],directions[j][1]))
                                break
                            else:
                                pins.append(possiblePin)
                                break
                        else:
                            break
                else:
                    break

        KnightMoves = [(-2,-1),(-2,1),(2,-1),(2,1),(-1,-2),(-1,2),(1,-2),(1,2)]

        for d in KnightMoves:
            endRow = startRow + d[0]
            endCol = startCol + d[1]

            if 0 <= endRow <= 7 and 0 <= endCol <= 7:
                endPiece = self.board[endRow][endCol]
                if endPiece[0] == enemyColor and endPiece[1] == "N":
                    inCheck = True
                    checks.append((endRow,endCol,d[0],d[1]))

        return inCheck,pins,checks


    def getAllPossibleMoves(self):
        moves = []
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]

                if p != "--" and (p[0] == 'w') == self.WhiteToMove:
                    self.moveFunctions[p[1]](r,c,moves)
        return moves

    def getPawnMoves(self,r,c,moves):
        PinnedDir = self.pinMap.get((r,c))
        isPinned  = PinnedDir is not None

        if self.WhiteToMove:
            dir = -1
            startRow = 6
            endRow = 0
            enemyColor = "b"
            kingRow,kingCol = self.WhiteKingLocation
        else:
            dir = 1
            startRow = 1
            endRow = 7
            enemyColor = "w"
            kingRow,kingCol = self.BlackKingLocation

        pawnPromotion = False

        if 0 <= r + dir <= 7 and self.board[r+dir][c] == "--":
            if not isPinned or PinnedDir == (dir,0):
                if r + dir == endRow:
                    pawnPromotion = True
                moves.append(Move((r,c),(r+dir,c),self.board,pawnPromotion=pawnPromotion))
                if r == startRow and self.board[r+2*dir][c] == "--":
                    moves.append(Move((r,c),(r+2*dir,c),self.board))
        if 0 <= r + dir <= 7 and 0 <= c-1 <= 7:
            if not isPinned or PinnedDir == (dir,-1):
                if self.board[r+dir][c-1][0] == enemyColor:
                    if r + dir == endRow:
                        pawnPromotion = True
                    moves.append(Move((r,c),(r+dir,c-1),self.board,pawnPromotion=pawnPromotion))
                if (r+dir,c-1) == self.enPassantPossible:
                    blockingPiece = False
                    AttackingPiece = False

                    if kingRow == r:
                        if kingCol < c:
                            insideRange = range(kingCol+1,c-1)
                            outsideRange = range(c+1,8)
                        else:
                            insideRange = range(c+1,kingCol)
                            outsideRange = range(c-2,-1,-1)
                        for i in insideRange:
                            if self.board[kingRow][i] != "--":
                                blockingPiece = True
                                break
                        for i in outsideRange:
                            piece = self.board[kingRow][i]
                            if piece[0] == enemyColor and (piece[1] == "Q" or piece[1] == "R"):
                                AttackingPiece = True
                                break
                            elif piece != "--":
                                blockingPiece = True
                                break

                    if (blockingPiece or not AttackingPiece):
                        moves.append(Move((r,c),(r+dir,c-1),self.board,enPassant=True))
        
        if 0 <= r + dir <= 7 and 0 <= c+1 <= 7:
            if not isPinned or PinnedDir == (dir,1):
                if self.board[r+dir][c+1][0] == enemyColor:
                    if r + dir == endRow:
                        pawnPromotion = True
                    moves.append(Move((r,c),(r+dir,c+1),self.board,pawnPromotion=pawnPromotion))
                if (r+dir,c+1) == self.enPassantPossible:
                    blockingPiece = False
                    AttackingPiece = False

                    if kingRow == r:
                        if kingCol < c:
                            insideRange = range(kingCol+1,c)
                            outsideRange = range(c+2,8)
                        else:
                            insideRange = range(c+2,kingCol)
                            outsideRange = range(c-1,-1,-1)
                        for i in insideRange:
                            if self.board[kingRow][i] != "--":
                                blockingPiece = True
                                break
                        for i in outsideRange:
                            piece = self.board[kingRow][i]
                            if piece[0] == enemyColor and (piece[1] == "Q" or piece[1] == "R"):
                                AttackingPiece = True
                                break
                            elif piece != "--":
                                blockingPiece = True
                                break

                    if (blockingPiece or not AttackingPiece):
                        moves.append(Move((r,c),(r+dir,c+1),self.board,enPassant=True))

    def getRookMoves(self,r,c,moves):
        PinnedDir = self.pinMap.get((r,c))
        isPinned  = PinnedDir is not None
            
        directions = ((-1,0),(0,-1),(1,0),(0,1))
        enemyColor = "b" if self.WhiteToMove else "w"

        for d in directions:
            for i in range(1,8):
                endRow = r + d[0]*i
                endCol = c + d[1]*i

                if 0 <= endRow < 8 and 0 <= endCol < 8:
                    if not isPinned or PinnedDir == d or PinnedDir == (-d[0],-d[1]):
                        endPiece = self.board[endRow][endCol]
                        if endPiece == "--":
                            moves.append(Move((r,c),(endRow,endCol),self.board))
                        elif endPiece[0] == enemyColor:
                            moves.append(Move((r,c),(endRow,endCol),self.board))
                            break
                        else:
                            break
                else:
                    break
                
    def getBishopMoves(self,r,c,moves):
        PinnedDir = self.pinMap.get((r,c))
        isPinned  = PinnedDir is not None

        directions = ((-1,-1),(1,-1),(1,1),(-1,1))
        enemyColor = "b" if self.WhiteToMove else "w"

        for d in directions:
            for i in range(1,8):
                endRow = r + d[0]*i
                endCol = c + d[1]*i

                if 0 <= endRow < 8 and 0 <= endCol < 8:
                    if not isPinned or PinnedDir == d or PinnedDir == (-d[0],-d[1]):
                        endPiece = self.board[endRow][endCol]
                        if endPiece == "--":
                            moves.append(Move((r,c),(endRow,endCol),self.board))
                        elif endPiece[0] == enemyColor:
                            moves.append(Move((r,c),(endRow,endCol),self.board))
                            break
                        else:
                            break
                else:
                    break

    def getKnightMoves(self,r,c,moves):
        if (r,c) in self.pinMap:
            return
        
        directions = ((-2,1),(-2,-1),(2,-1),(2,1),(1,2),(1,-2),(-1,2),(-1,-2))
        allyColor = "w" if self.WhiteToMove else "b"

        for d in directions:
            endRow = r + d[0]
            endCol = c + d[1]

            if 0 <= endRow < 8 and 0 <= endCol < 8:
                endPiece = self.board[endRow][endCol]
                if endPiece[0] != allyColor:
                    moves.append(Move((r,c),(endRow,endCol),self.board))

    def getQueenMoves(self,r,c,moves):
        self.getRookMoves(r,c,moves)
        self.getBishopMoves(r,c,moves)

    def getKingMoves(self,r,c,moves):
        directions = ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1))
        allyColor = "w" if self.WhiteToMove else "b"
        for d in directions:
            endRow = r + d[0]
            endCol = c + d[1]

            if 0 <= endRow <= 7 and 0 <= endCol <= 7:
                endPiece = self.board[endRow][endCol]

                if endPiece[0] != allyColor and endPiece[1] != "K":
                    self.board[r][c] = "--"
                    self.board[endRow][endCol] = "wK" if self.WhiteToMove else "bK"

                    if allyColor == "w":
                        self.WhiteKingLocation = (endRow,endCol)
                    else:
                        self.BlackKingLocation = (endRow,endCol)

                    inCheck,_,_= self.checkForPinsAndChecks()

                    self.board[r][c] = "wK" if self.WhiteToMove else "bK"
                    self.board[endRow][endCol] = endPiece

                    if allyColor == "w":
                        self.WhiteKingLocation = (r,c)
                    else:
                        self.BlackKingLocation = (r,c)

                    if not inCheck:
                        moves.append(Move((r,c),(endRow,endCol),self.board))
        self.getCastleMoves(r,c,moves,allyColor)

class CastleRights():
    def __init__(self,wks,wqs,bks,bqs):
        self.wks = wks
        self.wqs = wqs
        self.bks = bks
        self.bqs = bqs

class Move():
    """Represents a move and stores enough information to undo special moves."""

    ranksToRows = {"1" : 7,"2" : 6,"3" : 5,"4" : 4,
                   "5" : 3,"6" : 2,"7" : 1,"8" : 0}
    rowsToRanks = {v: k for k,v in ranksToRows.items()}
    filesToCols = {"a" : 0,"b" : 1,"c" : 2,"d" : 3,
                   "e" : 4,"f" : 5,"g" : 6,"h" : 7}
    colsToFiles = {v: k for k,v in filesToCols.items()}

    def __init__(self,startSq,endSq,board,pawnPromotion=False,enPassant=False,castlemove = False):
        self.startRow = startSq[0]
        self.startCol = startSq[1]
        self.endRow = endSq[0]
        self.endCol = endSq[1]
        self.pieceMoved = board[self.startRow][self.startCol]
        self.pieceCaptured = board[self.endRow][self.endCol]
        self.pawnPromotion = pawnPromotion
        self.enPassant = enPassant
        self.prev_enPassant = None
        self.castlemove = castlemove

        if self.enPassant:
            self.pieceCaptured = "bp" if self.pieceMoved == "wp" else "wp"
        self.moveID = self.startRow * 1000 + self.startCol * 100 + self.endRow * 10 + self.endCol

    def __eq__(self,other):
        if isinstance(other,Move):
            return self.moveID == other.moveID
        return False
    
    def getChessNotation(self):
        return self.getRankFile(self.startRow,self.startCol) + self.getRankFile(self.endRow,self.endCol)

    def getRankFile(self,r,c):
        return self.colsToFiles[c] + self.rowsToRanks[r] 