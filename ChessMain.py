from pathlib import Path

import pygame as p

import ChessEngine
import ChessAI

WIDTH = HEIGHT = 512
DIMENSION = 8
SQ_SIZE = HEIGHT // DIMENSION
MAX_FPS = 15
IMAGES = {}
BASE_DIR = Path(__file__).resolve().parent


    # Images are loaded from the Images/ directory beside this Python file.
def LoadImages():
    """Load the 12 local chess-piece PNGs from the project's Images/ folder."""
    pieces = ['bR','bN','bB','bQ','bK','bp','wR','wN','wB','wQ','wK','wp']
    for piece in pieces:
        image_path = BASE_DIR / "Images" / f"{piece}.png"
        if not image_path.is_file():
            raise FileNotFoundError(
                f"Missing chess-piece image: {image_path}\n"
                "Place all 12 PNG files inside the Images/ folder next to ChessMain.py."
            )
        image = p.image.load(str(image_path)).convert_alpha()
        IMAGES[piece] = p.transform.smoothscale(image, (SQ_SIZE, SQ_SIZE))


class SilentSound:
    """Fallback used when optional sound files are not present."""
    def play(self):
        pass


SOUNDS = {}
    # Sound effects are optional; missing or unreadable files use SilentSound.
def LoadSounds():
    sound_files = {
        "game-start": "game-start.mp3",
        "move-self": "move-self.mp3",
        "move-opp": "move-opponent.mp3",
        "capture": "capture.mp3",
        "check": "move-check.mp3",
        "castle": "castle.mp3",
        "promote": "promote.mp3",
        "game-end": "game-end.mp3",
    }
    for sound_name, filename in sound_files.items():
        sound_path = BASE_DIR / "sounds" / filename
        if sound_path.is_file():
            try:
                SOUNDS[sound_name] = p.mixer.Sound(str(sound_path))
            except p.error:
                SOUNDS[sound_name] = SilentSound()
        else:
            SOUNDS[sound_name] = SilentSound()


     # Set up the Pygame window, game state, assets, and event loop.
def main():
     p.init()
     screen = p.display.set_mode((WIDTH,HEIGHT))
     clock = p.time.Clock()
     screen.fill(p.Color("white"))
     gs = ChessEngine.GameState()
     validMoves = gs.getValidMoves()
     moveMade = False
     animate = False
     gameOver = False
     PlayerOne = True
     PlayerTwo = False
     LoadImages()
     LoadSounds()
     running = True
     sqSelected = ()
     PlayerClicks = []
     SOUNDS["game-start"].play()
     while running:
         humanTurn = (gs.WhiteToMove and PlayerOne) or (not gs.WhiteToMove and PlayerTwo)
         for e in p.event.get():
             if e.type == p.QUIT:
                 running = False
             elif e.type == p.MOUSEBUTTONDOWN:
                 if not gameOver and humanTurn:
                    location = p.mouse.get_pos()
                    col = location[0] // SQ_SIZE
                    row = location[1] // SQ_SIZE

                    if sqSelected == (row,col):
                        sqSelected = ()
                        PlayerClicks = []
                    else:
                        sqSelected = (row,col)
                        PlayerClicks.append(sqSelected)

                    if len(PlayerClicks) == 2:
                        move = ChessEngine.Move(PlayerClicks[0],PlayerClicks[1],gs.board)
                        print(move.getChessNotation())
                        for i in range(len(validMoves)):
                            if move == validMoves[i]:
                                gs.makeMove(validMoves[i])
                                moveMade = True
                                animate = True
                                sqSelected = ()
                                PlayerClicks = []
                        if not moveMade:
                            PlayerClicks = [sqSelected]
             elif e.type == p.KEYDOWN:
                  if e.key == p.K_z:
                      gs.undoMove()
                      moveMade = True
                      animate = False
                      gameOver = False
                  if e.key == p.K_r:
                      gs = ChessEngine.GameState()
                      validMoves = gs.getValidMoves()
                      sqSelected = ()
                      PlayerClicks = []
                      moveMade = False
                      animate = False
                      gameOver = False

         if not gameOver and not humanTurn:
             AIMove = ChessAI.bestnegaMaxAlphaBetaMove(gs,validMoves)
             if AIMove is None:
                AIMove = ChessAI.getRandomMoves(validMoves)
             gs.makeMove(AIMove)
             moveMade = True
             animate = True

         if moveMade:
             if animate:
                 animateMove(gs.moveLog[-1],screen,gs.board,clock)
             validMoves = gs.getValidMoves()
             if animate:
                 playMoveSound(gs)
             animate = True
             moveMade = False
    
         drawGameState(screen,gs,validMoves,sqSelected)

         if gs.checkMate:
             gameOver = True
             if gs.WhiteToMove:
                 drawText(screen,"Checkmate ! Black Wins ")
             else:
                 drawText(screen,"Checkmate ! White Wins ")
         elif gs.staleMate:
             gameOver = True
             drawText(screen,"Draw by StaleMate")
         elif ChessAI.insufficientMaterial(gs):
             gameOver = True
             drawText(screen,"Draw by insufficientMaterial")
         elif ChessAI.fiftyMoveDraw(gs):
             gameOver = True
             drawText(screen,"Draw by fiftyMoveRule")
         elif gs.isThreefoldRepetition():
             gameOver = True
             drawText(screen,"Draw by ThreefoldRepetitionRule")
         
         clock.tick(MAX_FPS)
         p.display.flip()

# Draw selection, legal-move, and check highlights on the board.
def highlightSquares(screen,gs,validMoves,sqSelected):

    if gs.checkMate or gs.staleMate:
        kingRow,kingCol = gs.WhiteKingLocation if gs.WhiteToMove else gs.BlackKingLocation

        s = p.Surface((SQ_SIZE,SQ_SIZE))
        s.set_alpha(180)

        if gs.checkMate:
            s.fill(p.Color("dark red"))
        else:
            s.fill(p.Color("gray"))

        screen.blit(s,(kingCol*SQ_SIZE,kingRow*SQ_SIZE))

    elif gs.inCheck:
        kingRow,kingCol = gs.WhiteKingLocation if gs.WhiteToMove else gs.BlackKingLocation

        s = p.Surface((SQ_SIZE,SQ_SIZE))
        s.set_alpha(150)
        s.fill(p.Color("red"))

        screen.blit(s,(kingCol*SQ_SIZE,kingRow*SQ_SIZE))

    if sqSelected != ():
        r,c = sqSelected
        if gs.board[r][c][0] == ("w" if gs.WhiteToMove else "b"):
            s = p.Surface((SQ_SIZE,SQ_SIZE))
            s.set_alpha(100)
            s.fill(p.Color("blue"))
            screen.blit(s,(c*SQ_SIZE,r*SQ_SIZE))

            s.fill(p.Color("yellow"))
            
            for move in validMoves:
                if (move.startRow == r and move.startCol == c):
                    screen.blit(s,(move.endCol*SQ_SIZE,move.endRow*SQ_SIZE))

# Redraw the board and pieces after each input or AI move.
def drawGameState(screen,gs,validMoves,sqSelected):
    drawBoard(screen)
    highlightSquares(screen,gs,validMoves,sqSelected)
    drawPieces(screen,gs.board)


def drawBoard(screen):
    colors = [p.Color("grey"),p.Color("dark green")]
    for r in range(DIMENSION):
        for c in range(DIMENSION):
            color = colors[(r+c)%2]
            p.draw.rect(screen,color,p.Rect(c*SQ_SIZE,r*SQ_SIZE,SQ_SIZE,SQ_SIZE))

def drawPieces(screen,board):
    for r in range(DIMENSION):
        for c in range(DIMENSION):
            piece = board[r][c]
            if piece != "--":
                screen.blit(IMAGES[piece],p.Rect(c*SQ_SIZE,r*SQ_SIZE,SQ_SIZE,SQ_SIZE))

# Animate a piece between its starting and destination squares.
def animateMove(move,screen,board,clock):
    colors = [p.Color("grey"),p.Color("dark green")]
    dR = move.endRow - move.startRow
    dC = move.endCol - move.startCol
    framesPerSquare = 2
    frameCount = (abs(dR) + abs(dC)) * framesPerSquare
    for frame in range(frameCount+1):
        r,c = (move.startRow + dR*frame/frameCount,move.startCol + dC*frame/frameCount)
        drawBoard(screen)
        drawPieces(screen,board)

        color = colors[(move.endRow + move.endCol)%2]
        endSquare = p.Rect(move.endCol*SQ_SIZE,move.endRow*SQ_SIZE,SQ_SIZE,SQ_SIZE)
        p.draw.rect(screen,color,endSquare)

        if move.pieceCaptured != "--":
            if move.enPassant:
                enpassantrow = move.endRow + 1 if move.pieceCaptured[0] == "b" else move.endRow - 1
                endSquare = p.Rect(move.endCol*SQ_SIZE,enpassantrow*SQ_SIZE,SQ_SIZE,SQ_SIZE)
            screen.blit(IMAGES[move.pieceCaptured],endSquare)
        screen.blit(IMAGES[move.pieceMoved],p.Rect(c*SQ_SIZE,r*SQ_SIZE,SQ_SIZE,SQ_SIZE))

        p.display.flip()
        clock.tick(60)

def drawText(screen,text):
    font = p.font.SysFont("Helvetica",32,True,False)
    textObject = font.render(text, 0,p.Color("Gray"))
    textLocation = p.Rect(0,0,WIDTH,HEIGHT).move(WIDTH/2-textObject.get_width()/2,HEIGHT/2 - textObject.get_height()/2)
    screen.blit(textObject,textLocation)
    textObject = font.render(text, 0,p.Color("Black"))
    screen.blit(textObject,textLocation.move(2,2))

def playMoveSound(gs):
    lastMove = gs.moveLog[-1]

    if gs.checkMate or gs.staleMate:
        SOUNDS["game-end"].play()

    elif gs.inCheck:
        SOUNDS["check"].play()

    elif lastMove.castlemove:
        SOUNDS["castle"].play()

    elif lastMove.pawnPromotion:
        SOUNDS["promote"].play()

    elif lastMove.pieceCaptured != "--":
        SOUNDS["capture"].play()

    else:
        if lastMove.pieceMoved[0] == "w":
            SOUNDS["move-self"].play()
        else:
            SOUNDS["move-opp"].play()
if __name__ == "__main__":
    main()
