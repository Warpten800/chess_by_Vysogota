import pygame
import sys
import chess
import chess.engine

# --- экран и размеры ---
W, H = 800, 640
ROWS, COLS = 8,8
SQ = 640//COLS

WHITE = (245,245,220)
BLACK = (119,148,85)
HL = (180,200,70)
CHK = (255,0,0)
LAST = (255,215,0)
TXT = (0,0,0)
BAR_BG = (200,200,200)

pygame.init()
screen = pygame.display.set_mode((W,H))
pygame.display.set_caption("Шахматы с ботом")

fnt = pygame.font.SysFont("Arial",20)
fntL = pygame.font.SysFont("Arial",30)

# ---- картинки ----
def load_images():
    pics = {"P":"Chess_plt60.png","p":"Chess_pdt60.png",
            "R":"Chess_rlt60.png","r":"Chess_rdt60.png",
            "N":"Chess_nlt60.png","n":"Chess_ndt60.png",
            "B":"Chess_blt60.png","b":"Chess_bdt60.png",
            "Q":"Chess_qlt60.png","q":"Chess_qdt60.png",
            "K":"Chess_klt60.png","k":"Chess_kdt60.png"}
    res = {}
    for k,f in pics.items():
        img = pygame.image.load("images/"+f)
        res[k] = pygame.transform.smoothscale(img,(SQ,SQ))
    return res

IMGS = load_images()

# --- шахматы ---
board = chess.Board()
sel = None
valids = []
anim = None
last_move = None
game_over = False
show_eval = False
eval_score = None

# --- движок ---
engine_path = r"stockfish/stockfish-windows-x86-64-avx2.exe"
eng = chess.engine.SimpleEngine.popen_uci(engine_path)
eng.configure({"Skill Level":5})
player = chess.WHITE

# -------------------
def draw_board():
    for r in range(ROWS):
        for c in range(COLS):
            clr = WHITE if (r+c)%2==0 else BLACK
            pygame.draw.rect(screen,clr,(c*SQ,r*SQ,SQ,SQ))
    if last_move:  # TODO: подсветка последнего хода
        for s in [last_move.from_square,last_move.to_square]:
            r = 7-chess.square_rank(s)
            c = chess.square_file(s)
            pygame.draw.rect(screen,LAST,(c*SQ,r*SQ,SQ,SQ))

def draw_pieces():
    for r in range(ROWS):
        for c in range(COLS):
            sq = chess.square(c,7-r)
            pc = board.piece_at(sq)
            if pc:
                screen.blit(IMGS[pc.symbol()],(c*SQ,r*SQ))

def draw_valid_moves():
    for m in valids:
        r = 7-chess.square_rank(m.to_square)
        c = chess.square_file(m.to_square)
        pygame.draw.circle(screen,(50,50,200),(c*SQ+SQ//2,r*SQ+SQ//2),10)

def highlight_check():
    ksq = board.king(board.turn)
    if ksq and board.is_check():
        r = 7-chess.square_rank(ksq)
        c = chess.square_file(ksq)
        pygame.draw.rect(screen,CHK,(c*SQ,r*SQ,SQ,SQ),4)

# --- анимация ---
def animate(mv):
    fr = 10
    from_sq = mv.from_square
    to_sq = mv.to_square
    pc = board.piece_at(from_sq).symbol()
    sr = 7 - chess.square_rank(from_sq)
    sc = chess.square_file(from_sq)
    er = 7 - chess.square_rank(to_sq)
    ec = chess.square_file(to_sq)
    dr = (er-sr)/fr
    dc = (ec-sc)/fr
    return {"piece":pc,"pos":[sc*SQ,sr*SQ],"delta":(dc*SQ/fr,dr*SQ/fr),"frames":fr,"to_square":to_sq}

def update_anim():
    global anim
    if anim:
        anim["pos"][0] += anim["delta"][0]
        anim["pos"][1] += anim["delta"][1]
        anim["frames"] -=1
        if anim["frames"]<=0:
            anim = None

def bot_move():
    try:
        res = eng.play(board,chess.engine.Limit(time=0.2))
        return res.move
    except:
        return None

def get_eval():
    try:
        info = eng.analyse(board,chess.engine.Limit(time=0.2))
        if info["score"].relative.score() is not None:
            return info["score"].relative.score()
        return None
    except:
        return None

# --- панель справа ---
def draw_panel():
    pygame.draw.rect(screen,(230,230,230),(640,0,W-640,H))
    lines = ["Хоткеи:","Z - Отмена","H - Подсказка","E - Показать/", "скрыть оценку","N - Новая игра"]
    for i,l in enumerate(lines):
        t = fnt.render(l,True,TXT)
        screen.blit(t,(650,20+i*30))
    # шкала оценки
    if show_eval and eval_score is not None:
        bh = 200
        bw = 30
        bx = 750
        by = H//2 - bh//2
        pygame.draw.rect(screen,BAR_BG,(bx,by,bw,bh))
        val = max(min(eval_score,1000),-1000)
        fh = int((val+1000)/2000*bh)
        fy = by + bh - fh
        clr = (200,0,0) if val<0 else (0,200,0)
        pygame.draw.rect(screen,clr,(bx,fy,bw,fh))

# ------------------- главный цикл -------------------
clock = pygame.time.Clock()
hist = []

while True:
    clock.tick(60)
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            eng.quit()
            pygame.quit()
            sys.exit()
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_z:
                if hist:
                    board.pop()
                    hist.pop()
                    last_move = hist[-1] if hist else None
            elif e.key == pygame.K_h:
                if not game_over:
                    mv = bot_move()
                    if mv:
                        anim = animate(mv)
                        board.push(mv)
                        hist.append(mv)
                        last_move = mv
                        if board.is_checkmate() or board.is_stalemate() or board.is_insufficient_material():
                            game_over = True
            elif e.key == pygame.K_e:
                if show_eval:
                    show_eval = False
                else:
                    eval_score = get_eval()
                    show_eval = True
            elif e.key == pygame.K_n:
                board.reset()
                hist.clear()
                sel = None
                valids = []
                anim = None
                last_move = None
                game_over = False
                show_eval = False
                eval_score = None
        elif e.type == pygame.MOUSEBUTTONDOWN and not anim and not game_over:
            x,y = e.pos
            if x>640: continue
            c,r = x//SQ, y//SQ
            sq = chess.square(c,7-r)
            pc = board.piece_at(sq)
            if sel is None:
                if pc and pc.color == board.turn:
                    sel = sq
                    valids = [m for m in board.legal_moves if m.from_square==sel]
            else:
                mv = next((m for m in valids if m.to_square==sq),None)
                if mv:
                    if board.piece_at(sel).piece_type==chess.PAWN and chess.square_rank(sq) in [0,7]:
                        mv = chess.Move(sel,sq,promotion=chess.QUEEN)
                    anim = animate(mv)
                    board.push(mv)
                    hist.append(mv)
                    last_move = mv
                    if board.is_checkmate() or board.is_stalemate() or board.is_insufficient_material():
                        game_over = True
                sel = None
                valids = []

    # ход бота
    if board.turn!=player and not anim and not game_over:
        mv = bot_move()
        if mv:
            anim = animate(mv)
            board.push(mv)
            hist.append(mv)
            last_move = mv
            if board.is_checkmate() or board.is_stalemate() or board.is_insufficient_material():
                game_over = True
        else:
            game_over = True

    draw_board()
    draw_pieces()
    if sel: draw_valid_moves()
    highlight_check()
    draw_panel()
    update_anim()
    pygame.display.flip()
