import pygame, random
from dataclasses import dataclass
from typing import Tuple

FPS=60; TILE=200; SCREEN_W=600; SCREEN_H=600
SKY=(100,180,255); GRID_LINE=(160,210,255)
PIPE_G=(60,170,60); PIPE_D=(40,130,40)
BIRD1_C=(255,210,60); BIRD2_C=(255,90,90)
TEXT_C=(30,30,30); WHITE=(255,255,255)
GRAVITY=0.55; FLAP=-8.5
BASE_SPEED=4.0; SPEED_STEP=0.35; MAX_SPEED=14.0
PIPE_GAP=150; PIPE_WIDTH=70; PIPE_SPACING=260; WIN_SCORE=100

@dataclass
class Bird:
    x: float; y: float; color: Tuple[int,int,int]
    score: int = 0; vy: float = 0.0; radius: int = 18
    def flap(self): self.vy = FLAP
    def update(self):
        self.vy += GRAVITY; self.y += self.vy
    def rect(self):
        return pygame.Rect(int(self.x-self.radius), int(self.y-self.radius),
                           self.radius*2, self.radius*2)

@dataclass
class Pipe:
    x: float; gap_y: float
    passed_p1: bool = False; passed_p2: bool = False
    def top(self): return pygame.Rect(int(self.x),0,PIPE_WIDTH,int(self.gap_y))
    def bottom(self):
        return pygame.Rect(int(self.x),int(self.gap_y+PIPE_GAP),
                           PIPE_WIDTH, SCREEN_H-int(self.gap_y+PIPE_GAP))

class FlappyGame:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Flappy Bird 2P")
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 22, bold=True)
        self.big = pygame.font.SysFont("arial", 40, bold=True)
        self.menu_font = pygame.font.SysFont("arial", 30, bold=True)
        self.wins = {1: 0, 2: 0}
        
        self.state = "MENU" 
        self.players = 1
        self.reset_round()

    def reset_round(self):
        self.p1 = Bird(TILE*0.6, SCREEN_H/2, BIRD1_C)
        self.p2 = Bird(TILE*1.1, SCREEN_H/2+60, BIRD2_C)
        self.speed = BASE_SPEED; self.pipes = []
        for i in range(1,5): self._spawn(SCREEN_W+i*PIPE_SPACING)
        self.winner = 0
        self.p1.score = 0
        self.p2.score = 0

    def _spawn(self, x):
        self.pipes.append(Pipe(x, random.randint(60, SCREEN_H-PIPE_GAP-60)))

    def update(self):
        if self.state != "PLAY": return
        
        self.p1.update()
        if self.players == 2:
            self.p2.update()
            
        for p in self.pipes: p.x -= self.speed
        self.pipes = [p for p in self.pipes if p.x+PIPE_WIDTH > 0]
        if not self.pipes or self.pipes[-1].x < SCREEN_W-PIPE_SPACING: self._spawn(SCREEN_W)
        
        for p in self.pipes:
            for b,k in ((self.p1,"p1"),(self.p2,"p2")):
                if self.players == 1 and k == "p2": continue
                a = f"passed_{k}"
                if not getattr(p,a) and p.x+PIPE_WIDTH < b.x:
                    setattr(p,a,True); b.score += 1
                    self.speed = min(self.speed+SPEED_STEP, MAX_SPEED)
                    
        hit = self._hit(self.p1)
        if self.players == 2:
            hit = hit or self._hit(self.p2)
            
        if hit:
            self.state = "GAME_OVER"
            return
            
        win_p1 = self.p1.score >= WIN_SCORE
        win_p2 = (self.players == 2) and (self.p2.score >= WIN_SCORE)
        
        if win_p1 or win_p2:
            self.state = "GAME_OVER"
            self.winner = 1 if self.p1.score >= self.p2.score else 2
            self.wins[self.winner] += 1

    def _hit(self, b):
        if b.y-b.radius < 0 or b.y+b.radius > SCREEN_H: return True
        r = b.rect()
        return any(r.colliderect(p.top()) or r.colliderect(p.bottom()) for p in self.pipes)

    def draw_menu(self):
        self.screen.fill(SKY)
        title = self.big.render("FLAPPY BIRD", True, WHITE)
        self.screen.blit(title, title.get_rect(center=(300, 120)))
        
        btn1_rect = pygame.Rect(150, 250, 300, 60)
        btn2_rect = pygame.Rect(150, 350, 300, 60)
        
        pygame.draw.rect(self.screen, (50, 150, 50), btn1_rect, border_radius=10)
        pygame.draw.rect(self.screen, (150, 50, 50), btn2_rect, border_radius=10)
        
        txt1 = self.menu_font.render("1. ОДИН ИГРОК", True, WHITE)
        txt2 = self.menu_font.render("2. ВДВОЁМ", True, WHITE)
        
        self.screen.blit(txt1, txt1.get_rect(center=btn1_rect.center))
        self.screen.blit(txt2, txt2.get_rect(center=btn2_rect.center))
        
        hint = self.font.render("Тапни по кнопке", True, TEXT_C)
        self.screen.blit(hint, hint.get_rect(center=(300, 480)))

    def draw(self):
        if self.state == "MENU":
            self.draw_menu()
            pygame.display.flip()
            return

        self.screen.fill(SKY)
        for c in range(1,3):
            pygame.draw.line(self.screen, GRID_LINE, (c*TILE,0), (c*TILE,SCREEN_H), 2)
        for r in range(1,3):
            pygame.draw.line(self.screen, GRID_LINE, (0,r*TILE), (SCREEN_W,r*TILE), 2)
            
        for p in self.pipes:
            for rect in (p.top(), p.bottom()):
                pygame.draw.rect(self.screen, PIPE_G, rect)
                pygame.draw.rect(self.screen, PIPE_D, rect, 4)
                
        for b in (self.p1, self.p2 if self.players == 2 else None):
            if b is None: continue
            pygame.draw.circle(self.screen, b.color, (int(b.x), int(b.y)), b.radius)
            pygame.draw.circle(self.screen, (0,0,0), (int(b.x), int(b.y)), b.radius, 2)
            pygame.draw.circle(self.screen, WHITE, (int(b.x)+6, int(b.y)-5), 5)
            pygame.draw.circle(self.screen, (0,0,0), (int(b.x)+8, int(b.y)-5), 2)
            
        s1 = self.font.render(f"P1: {self.p1.score}/{WIN_SCORE}", True, TEXT_C)
        self.screen.blit(s1, (10,10))
        
        if self.players == 2:
            s2 = self.font.render(f"P2: {self.p2.score}/{WIN_SCORE}", True, TEXT_C)
            self.screen.blit(s2, (SCREEN_W-s2.get_width()-10, 10))
            # Разделительная линия для двух игроков
            pygame.draw.line(self.screen, (255,255,255), (SCREEN_W//2, 0), (SCREEN_W//2, SCREEN_H), 2)

        if self.state == "GAME_OVER":
            ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            ov.fill((0,0,0,180)); self.screen.blit(ov, (0,0))
            
            if self.winner:
                col = BIRD1_C if self.winner == 1 else BIRD2_C
                t = self.big.render(f"Победил игрок {self.winner}!", True, col)
                self.screen.blit(t, t.get_rect(center=(300,250)))
            else:
                t = self.big.render("ВЫ ВРЕЗАЛИСЬ", True, (255,50,50))
                self.screen.blit(t, t.get_rect(center=(300,250)))

            h = self.font.render("Тапни - Играть заново", True, WHITE)
            self.screen.blit(h, h.get_rect(center=(300,380)))
            
        pygame.display.flip()

    def run(self):
        while True:
            self.clock.tick(FPS)
            for e in pygame.event.get():
                if e.type == pygame.QUIT: 
                    pygame.quit(); return
                
                # Обработка тапов (Android) и кликов мыши (ПК)
                if e.type == pygame.MOUSEBUTTONDOWN or e.type == pygame.FINGERDOWN:
                    if e.type == pygame.MOUSEBUTTONDOWN:
                        x, y = e.pos
                    else:
                        x = e.x * SCREEN_W
                        y = e.y * SCREEN_H

                    if self.state == "MENU":
                        if 250 <= y <= 310:
                            self.players = 1; self.reset_round(); self.state = "PLAY"
                        elif 350 <= y <= 410:
                            self.players = 2; self.reset_round(); self.state = "PLAY"
                    
                    elif self.state == "PLAY":
                        if self.players == 1:
                            self.p1.flap() # В одиночной игре тап где угодно
                        else:
                            # Вдвоем: левая половина - P1, правая - P2
                            if x < SCREEN_W / 2:
                                self.p1.flap()
                            else:
                                self.p2.flap()
                                
                    elif self.state == "GAME_OVER":
                        self.reset_round()
                        self.state = "PLAY"
                
                # Клавиатура (для ПК)
                if e.type == pygame.KEYDOWN:
                    if self.state == "MENU":
                        if e.key == pygame.K_1: self.players = 1; self.reset_round(); self.state = "PLAY"
                        elif e.key == pygame.K_2: self.players = 2; self.reset_round(); self.state = "PLAY"
                    elif self.state == "PLAY":
                        if e.key == pygame.K_SPACE or e.key == pygame.K_w: self.p1.flap()
                        if self.players == 2 and e.key == pygame.K_UP: self.p2.flap()
                    elif self.state == "GAME_OVER":
                        if e.key == pygame.K_SPACE: self.reset_round(); self.state = "PLAY"
                            
            self.update()
            self.draw()

if __name__ == "__main__":
    FlappyGame().run()
