import random
import time

# Piece values and piece-square tables guide the static board evaluation.
pieceScore = {"K" : 0 , "Q" : 900,"R" : 500,"N" : 320,"B" : 330,"p" : 100}

pawnTable = [
    [100, 100, 100, 100, 100, 100, 100, 100],
    [150, 150, 150, 150, 150, 150, 150, 150],
    [110, 110, 120, 130, 130, 120, 110, 110],
    [105, 105, 110, 125, 125, 110, 105, 105],
    [100, 100, 100, 120, 120, 100, 100, 100],
    [105, 95, 90, 100, 100, 90, 95, 105],
    [105, 110, 110, 80, 80, 110, 110, 105],
    [100, 100, 100, 100, 100, 100, 100, 100]
]

knightTable = [
    [270, 280, 290, 290, 290, 290, 280, 270],
    [280, 300, 320, 325, 325, 320, 300, 280],
    [290, 325, 330, 335, 335, 330, 325, 290],
    [290, 320, 335, 340, 340, 335, 320, 290],
    [290, 325, 335, 340, 340, 335, 325, 290],
    [290, 320, 330, 335, 335, 330, 320, 290],
    [280, 300, 320, 320, 320, 320, 300, 280],
    [270, 280, 290, 290, 290, 290, 280, 270]
]

bishopTable = [
    [310, 320, 320, 320, 320, 320, 320, 310],
    [320, 335, 330, 330, 330, 330, 335, 320],
    [320, 340, 340, 340, 340, 340, 340, 320],
    [320, 330, 340, 340, 340, 340, 330, 320],
    [320, 335, 335, 340, 340, 335, 335, 320],
    [320, 330, 335, 340, 340, 335, 330, 320],
    [320, 330, 330, 330, 330, 330, 330, 320],
    [310, 320, 320, 320, 320, 320, 320, 310]
]

rookTable = [
    [500, 500, 500, 505, 505, 500, 500, 500],
    [505, 510, 510, 510, 510, 510, 510, 505],
    [495, 500, 500, 500, 500, 500, 500, 495],
    [495, 500, 500, 500, 500, 500, 500, 495],
    [495, 500, 500, 500, 500, 500, 500, 495],
    [495, 500, 500, 500, 500, 500, 500, 495],
    [495, 500, 500, 500, 500, 500, 500, 495],
    [500, 500, 500, 500, 500, 500, 500, 500]
]

queenTable = [
    [880, 890, 890, 895, 895, 890, 890, 880],
    [890, 900, 900, 900, 900, 900, 900, 890],
    [890, 900, 905, 905, 905, 905, 900, 890],
    [895, 900, 905, 905, 905, 905, 900, 895],
    [900, 900, 905, 905, 905, 905, 900, 895],
    [890, 905, 905, 905, 905, 905, 900, 890],
    [890, 900, 905, 900, 900, 900, 900, 890],
    [880, 890, 890, 895, 895, 890, 890, 880]
]

kingTable = [
    [20, 30, 10, 0, 0, 10, 30, 20],
    [20, 20, 0, 0, 0, 0, 20, 20],
    [-10, -20, -20, -20, -20, -20, -20, -10],
    [-20, -30, -30, -40, -40, -30, -30, -20],
    [-30, -40, -40, -50, -50, -40, -40, -30],
    [-30, -40, -40, -50, -50, -40, -40, -30],
    [-30, -40, -40, -50, -50, -40, -40, -30],
    [-30, -40, -40, -50, -50, -40, -40, -30]
]

EndgameKingTable = [
    [-50, -40, -30, -20, -20, -30, -40, -50],
    [-30, -20, -10,   0,   0, -10, -20, -30],
    [-30, -10,  20,  30,  30,  20, -10, -30],
    [-30, -10,  30,  40,  40,  30, -10, -30],
    [-30, -10,  30,  40,  40,  30, -10, -30],
    [-30, -10,  20,  30,  30,  20, -10, -30],
    [-30, -20, -10,   0,   0, -10, -20, -30],
    [-50, -40, -30, -20, -20, -30, -40, -50]
]

pieceSquareTables = {
    "p": pawnTable,
    "N": knightTable,
    "B": bishopTable,
    "R": rookTable,
    "Q": queenTable,
    "K": kingTable
}

CHECKMATE = 100000
STALEMATE = 0
DEPTH = 3
ENDGAME_THRESHOLD = 2600
THINK_TIME = 5
searchDeadline = 0
nodes = 0  # Recursive search nodes visited by the currently running search.

class SearchTimeout(Exception):
    pass

def getRandomMoves(validMoves):
    return validMoves[random.randint(0,len(validMoves)-1)]

def getBestMove(gs,validMoves):
    isWhiteTurn = gs.WhiteToMove
    BestMove = None
    maxScore = -CHECKMATE if isWhiteTurn else CHECKMATE
    validMoves.sort(key=scoreMove, reverse=True)
    for moves in validMoves:
        gs.makeMove(moves)
        oppMoves = gs.getValidMoves()

        if gs.checkMate:
            score = CHECKMATE if isWhiteTurn else -CHECKMATE
        elif gs.staleMate:
            score = STALEMATE
        else:
            oppScore = CHECKMATE if isWhiteTurn else -CHECKMATE

            for move in oppMoves:
                gs.makeMove(move)
                gs.getValidMoves()

                if gs.checkMate:
                    currScore = -CHECKMATE if isWhiteTurn else CHECKMATE        
                elif gs.staleMate:
                    currScore = STALEMATE
                else:
                    currScore = scoreBoard(gs)
                gs.undoMove()

                if isWhiteTurn:
                    oppScore = min(oppScore,currScore)
                else:
                    oppScore = max(oppScore,currScore)
            score = oppScore
        gs.undoMove()

        if isWhiteTurn:
            if score > maxScore:
                maxScore = score
                BestMove = moves
        else:
            if score < maxScore:
                maxScore = score
                BestMove = moves

    return BestMove

# Search entry points reset the node counter before each algorithm run.
def bestMinMaxMove(gs,validMoves,depth=DEPTH):
    global nextMove,nodes
    nextMove = None
    nodes = 0
    validMoves.sort(key=scoreMove, reverse=True)
    MinMax(gs,validMoves,depth,gs.WhiteToMove)
    return nextMove

def bestnegaMaxMove(gs,validMoves,depth=DEPTH):
    global nextMove,nodes
    nextMove = None
    nodes = 0
    validMoves.sort(key=scoreMove, reverse=True)
    negaMax(gs,validMoves,depth,1 if gs.WhiteToMove else -1)
    return nextMove

# Iterative deepening keeps the best move from the last completed depth.
def bestnegaMaxAlphaBetaMove(gs,validMoves):
    global previousBestMove,nextMove,searchDeadline,nodes
    previousBestMove = None
    nextMove = None
    nextMove = validMoves[0] if validMoves else None
    nodes = 0
    searchDeadline = time.monotonic() + THINK_TIME

    validMoves.sort(key=scoreMove, reverse=True)

    for currentDepth in range(1,30):
        previousBestMove = nextMove

        try:
            negaMaxAlphaBeta(
                gs,
                validMoves,
                currentDepth,
                -CHECKMATE,
                CHECKMATE,
                1 if gs.WhiteToMove else -1,
                0)
            previousBestMove = nextMove
        except SearchTimeout:
            nextMove = previousBestMove
            break

    return nextMove

def bestnegaMaxAlphaBetaFixedDepthMove(gs,validMoves,depth,order_moves=True):
    """Search exactly ``depth`` plies without the gameplay time limit.

    This entry point is intended for reproducible algorithm benchmarks. The
    normal game should continue to use bestnegaMaxAlphaBetaMove(), which uses
    iterative deepening and THINK_TIME.
    """
    global previousBestMove,nextMove,searchDeadline,nodes
    previousBestMove = None
    nextMove = None
    nodes = 0
    searchDeadline = float("inf")
    if order_moves:
        validMoves.sort(key=scoreMove, reverse=True)
    negaMaxAlphaBeta(
        gs,
        validMoves,
        depth,
        -CHECKMATE,
        CHECKMATE,
        1 if gs.WhiteToMove else -1,
        0,
        order_moves,
    )
    return nextMove


# Negamax uses one score perspective; each recursive level negates the child score.
def negaMax(gs,validMoves,depth,turnMultiplier,ply=0):
    global nextMove,nodes
    nodes += 1
    if gs.isThreefoldRepetition():
        return 0
    if not validMoves:
        return -CHECKMATE if gs.checkMate else STALEMATE
    if depth == 0:
        return turnMultiplier * scoreBoard(gs)

    maxScore = -CHECKMATE
    for move in validMoves:
        gs.makeMove(move)
        try:
            nextMoves = gs.getValidMoves()
            score = -negaMax(gs,nextMoves,depth-1,-turnMultiplier,ply+1)
        finally:
            gs.undoMove()
        if score > maxScore:
            maxScore = score
            if ply == 0:
                nextMove = move
    return maxScore

# Alpha-beta prunes a branch once it cannot improve the current result.
def negaMaxAlphaBeta(gs,validMoves,depth,alpha,beta,turnMultiplier,ply=0,orderMoves=True):
    global previousBestMove,nextMove,nodes
    nodes += 1
    if nodes % 1024 == 0 and time.monotonic() >= searchDeadline:
        raise SearchTimeout
    
    if gs.isThreefoldRepetition():
        return 0
    
    if len(validMoves) == 0:
        if gs.checkMate:
            return -CHECKMATE + ply
        return 0
    
    if depth == 0:
        return turnMultiplier * scoreBoard(gs)
    
    if orderMoves:
        if ply == 0 and previousBestMove is not None:
            validMoves.sort(
                key=lambda move: (move == previousBestMove, scoreMove(move)),
                reverse=True
            )
        else:
            validMoves.sort(key=scoreMove, reverse=True)

    maxScore = -CHECKMATE
    for move in validMoves:
        gs.makeMove(move)

        try:
            nextMoves = gs.getValidMoves()
            score = -negaMaxAlphaBeta(
                gs,
                nextMoves,
                depth-1,
                -beta,
                -alpha,
                -turnMultiplier,
                ply+1,
                orderMoves)
        finally:
            gs.undoMove()
        if score > maxScore:
            maxScore = score
            if ply == 0:
                nextMove = move
        alpha = max(alpha,maxScore)
        if alpha >= beta:
            break
    return maxScore

# Minimax explicitly alternates between maximizing and minimizing players.
def MinMax(gs,validMoves,depth,WhiteToMove,ply=0):
    global nextMove,nodes
    nodes += 1
    if gs.isThreefoldRepetition():
        return 0
    if not validMoves:
        return scoreBoard(gs)
    if depth == 0:
        return scoreBoard(gs)

    if WhiteToMove:
        maxScore = -CHECKMATE
        for move in validMoves:
            gs.makeMove(move)
            try:
                nextMoves = gs.getValidMoves()
                score = MinMax(gs,nextMoves,depth-1,False,ply+1)
            finally:
                gs.undoMove()
            if score > maxScore:
                maxScore = score
                if ply == 0:
                    nextMove = move
        return maxScore
    else:
        minScore = CHECKMATE
        for move in validMoves:
            gs.makeMove(move)
            try:
                nextMoves = gs.getValidMoves()
                score = MinMax(gs,nextMoves,depth-1,True,ply+1)
            finally:
                gs.undoMove()
            if score < minScore:
                minScore = score
                if ply == 0:
                    nextMove = move
        return minScore

# Evaluation features below add positional bonuses and penalties beyond material.
def kingSafety(gs,color,endGame):
    if endGame:
        return 0

    kingRow,kingCol = gs.WhiteKingLocation if color == "w" else gs.BlackKingLocation
    sign = 1 if color == "w" else -1
    homeRow = 7 if color == "w" else 0

    score = 0

    if kingRow == homeRow and kingCol in (2,6):
        score += 40

    shieldRow = kingRow + (-1 if color == "w" else 1)

    if 0 <= shieldRow <= 7:
        for col in range(max(0,kingCol-1),min(8,kingCol+2)):
            if gs.board[shieldRow][col] == color + "p":
                score += 12

    return sign * score

def pawnStructure(gs,color):
    pawns = [(r, c) for r in range(8) for c in range(8) if gs.board[r][c] == color + "p"]

    pawnSet = set(pawns)
    filesCount = [0]*8

    for r,c in pawns:
        filesCount[c] += 1

    score = 0
    for c in range(8):
        if filesCount[c] > 1:
            score -= 20 * (filesCount[c] -1)

    for r,c in pawns:
        left = filesCount[c-1] if c > 0 else 0
        right = filesCount[c+1] if c < 7 else 0

        if left == 0 and right == 0:
            score -= 20

        connected = any(
            (nr, nc) in pawnSet
            for nr in (r - 1, r + 1)
            for nc in (c - 1, c + 1)
            if 0 <= nr < 8 and 0 <= nc < 8
        )
        if connected:
            score += 15

        supportRow = r + (1 if color == "w" else -1)

        if 0 <= supportRow <= 7:
            if ((supportRow,c-1) in pawnSet and c > 0) or ((supportRow,c+1) in pawnSet and c < 7):
                score += 10

    return score if color == "w" else -score

def passedPawnBonus(gs, color):
    enemyColor = "b" if color == "w" else "w"
    bonus = [0, 5, 15, 30, 55, 90, 150, 0]

    minEnemyRow = [8] * 8
    maxEnemyRow = [-1] * 8

    pawns = []
    for r in range(8):
        for c in range(8):
            piece = gs.board[r][c]

            if piece == color + "p":
                pawns.append((r, c))

            elif piece == enemyColor + "p":
                minEnemyRow[c] = min(minEnemyRow[c], r)
                maxEnemyRow[c] = max(maxEnemyRow[c], r)

    score = 0

    for r, c in pawns:
        passed = True

        for ec in range(max(0, c - 1), min(8, c + 2)):
            if color == "w" and minEnemyRow[ec] < r:
                passed = False
                break
            if color == "b" and maxEnemyRow[ec] > r:
                passed = False
                break

        if passed:
            advancement = 6 - r if color == "w" else r - 1
            score += bonus[advancement]

    return score if color == "w" else -score

def is_endGame(gs):
    total_material = 0

    for r in range(8):
        for c in range(8):
            piece = gs.board[r][c]
            if piece == "--" or piece[1] in ("K","p"):
                continue
            total_material += pieceScore[piece[1]]
    return total_material <= ENDGAME_THRESHOLD

def openingPrinciples(gs):
    if len(gs.moveLog) > 30:
        return 0

    score = 0

    for color, sign, homeRow in [("w", 1, 7), ("b", -1, 0)]:

        for c in (1, 6):
            if gs.board[homeRow][c] != color + "N":
                score += sign * 25

        for c in (2, 5):
            if gs.board[homeRow][c] != color + "B":
                score += sign * 15

        for r, c in [(3,3), (3,4), (4,3), (4,4)]:
            piece = gs.board[r][c]

            if piece != "--" and piece[0] == color:
                if piece[1] == "p":
                    score += sign * 15
                elif piece[1] in ("N", "B"):
                    score += sign * 10

    return score

def insufficientMaterial(gs):

    remaining = []

    for r in range(8):
        for c in range(8):

            piece = gs.board[r][c]

            if piece == "--" or piece[1] == "K":
                continue

            remaining.append((piece, r, c))

    if len(remaining) == 0:
        return True

    if len(remaining) == 1:
        if remaining[0][0][1] in ("B", "N"):
            return True

    if all(piece[1] == "B" for piece, r, c in remaining):

        colors = set()
        for piece, r, c in remaining:
            colors.add((r + c) % 2)

        if len(colors) == 1:
            return True

    return False

def fiftyMoveDraw(gs):
    if len(gs.moveLog) < 100:
        return False

    for move in gs.moveLog[-100:]:
        if move.pieceMoved[1] == "p" or move.pieceCaptured != "--":
            return False
    return True

# Combine material, piece placement, and positional features into one score.
def scoreBoard(gs):
    if gs.checkMate:
        return -CHECKMATE if gs.WhiteToMove else CHECKMATE
    if gs.staleMate:
        return STALEMATE
    if insufficientMaterial(gs) or fiftyMoveDraw(gs):
        return 0
    endgame = is_endGame(gs)
    score = 0
    for r in range(8):
        for c in range(8):
            piece = gs.board[r][c]
            if piece == "--":
                continue

            color = piece[0]
            pieceType = piece[1]
            sign = 1 if color == "w" else -1
            relativeRow = 7 - r if color == "w" else r

            if pieceType == "K" and endgame:
                score += sign * EndgameKingTable[relativeRow][c]
            else:
                score += sign * pieceSquareTables[pieceType][relativeRow][c]

    score += kingSafety(gs, "w",endgame)
    score += kingSafety(gs, "b",endgame)

    score += pawnStructure(gs, "w")
    score += pawnStructure(gs, "b")

    score += passedPawnBonus(gs, "w")
    score += passedPawnBonus(gs, "b")

    score += openingPrinciples(gs)

    return score

# Order captures/promotions first so alpha-beta can find cutoffs earlier.
def scoreMove(move):
    score = 0

    if move.pieceCaptured != "--":
        victim = pieceScore[move.pieceCaptured[1]]
        attacker = pieceScore[move.pieceMoved[1]]

        score += 10 * victim - attacker

    if move.pawnPromotion:
        score += pieceScore["Q"] - pieceScore["p"]

    if move.castlemove:
        score += 50

    return score
