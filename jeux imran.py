import pygame
import sys
import random
import requests # Pour envoyer et recevoir les données du serveur (pip install requests)

pygame.init()

WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cube Rush")

clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 35, True)
small_font = pygame.font.SysFont("consolas", 20, True)

# --- URL DE TON SERVEUR BACKEND ---
SERVER_URL = "https://ton-serveur-api.com" 

player_name = ""
is_logged_in = False
leaderboard_data = []

# --- FONCTIONS RESEAU ---
def login_player(username):
    """ Envoie une requête au serveur pour identifier le joueur """
    try:
        response = requests.post(f"{SERVER_URL}/login", json={"username": username}, timeout=3)
        if response.status_code == 200:
            return True
    except requests.exceptions.RequestException:
        print("Erreur de connexion au serveur, mode hors-ligne.")
    return True # Permet de jouer même sans serveur pour les tests

def send_score(username, score):
    """ Envoie le score au serveur après une défaite """
    try:
        requests.post(f"{SERVER_URL}/score", json={"username": username, "score": score}, timeout=2)
    except requests.exceptions.RequestException:
        pass

def fetch_leaderboard():
    """ Récupère le Top 5 mondial """
    try:
        res = requests.get(f"{SERVER_URL}/leaderboard", timeout=2)
        if res.status_code == 200:
            return res.json() # Doit renvoyer une liste: [{"name": "Alice", "score": 42}, ...]
    except requests.exceptions.RequestException:
        pass
    return [{"name": "Serveur Hors-Ligne", "score": 0}]

# --- COULEURS ---
BG = (15, 15, 40)
CYAN = (0, 240, 255)
RED = (255, 50, 80)
GREEN = (0, 255, 120)
WHITE = (255, 255, 255)
GOLD = (255, 215, 0)

# --- ECRAN DE LOGIN ---
def show_login_screen():
    global player_name, is_logged_in
    input_box = pygame.Rect(350, 280, 300, 50)
    active = True
    
    while active:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if len(player_name.strip()) > 0:
                        login_player(player_name)
                        active = False
                elif event.key == pygame.K_BACKSPACE:
                    player_name = player_name[:-1]
                else:
                    if len(player_name) < 12:
                        player_name += event.unicode

        screen.fill(BG)
        
        # Consigne
        txt = font.render("Entrez votre Pseudo :", True, WHITE)
        screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, 200))
        
        # Boîte de saisie
        pygame.draw.rect(screen, CYAN, input_box, 2, border_radius=5)
        txt_surface = font.render(player_name, True, CYAN)
        screen.blit(txt_surface, (input_box.x + 10, input_box.y + 8))
        
        hint = small_font.render("Appuyez sur ENTRÉE pour valider", True, WHITE)
        screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 350))

        pygame.display.flip()
        clock.tick(60)

# Lancement de l'écran de connexion au démarrage
show_login_screen()

# --- VARIABLES DU JEU ---
size = 45
x, y = 150, 455
vel_y = 0
gravity = 1.2
jump = -14
angle = 0
ground = 500

obstacles = [pygame.Rect(800 + i * 350, 460, 45, 40) for i in range(6)]
speed = 7
score = 0
game_over = False
score_sent = False

# --- BOUCLE PRINCIPALE ---
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if y >= ground - size and not game_over:
                    vel_y = jump

            if event.key == pygame.K_r and game_over:
                game_over = False
                score_sent = False
                score = 0
                y = ground - size
                vel_y = 0
                for i, o in enumerate(obstacles):
                    o.x = 800 + i * 350

    if not game_over:
        # Physique
        vel_y += gravity
        y += vel_y

        if y + size >= ground:
            y = ground - size
            vel_y = 0
            angle = 0

        if y < ground - size:
            angle += 12

        player = pygame.Rect(x + 8, y + 8, size - 16, size - 16)

        for o in obstacles:
            o.x -= speed

            if o.right < 0:
                o.x = WIDTH + random.randint(300, 500)
                score += 1

            if player.colliderect(o):
                game_over = True

    # --- DESSIN ---
    screen.fill(BG)

    # Étoiles
    for i in range(40):
        pygame.draw.circle(screen, (50, 50, 90), ((i * 70) % WIDTH, (i * 43) % 300), 2)

    # Sol
    pygame.draw.rect(screen, GREEN, (0, ground, WIDTH, 100))

    # Pics
    for o in obstacles:
        pygame.draw.polygon(screen, RED, [(o.left, o.bottom), (o.centerx, o.top), (o.right, o.bottom)])

    # Cube
    cube = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.rect(cube, CYAN, (0, 0, size, size), border_radius=8)
    cube = pygame.transform.rotate(cube, angle)
    screen.blit(cube, (x + size // 2 - cube.get_width() // 2, y + size // 2 - cube.get_height() // 2))

    # Score & Joueur
    txt = font.render(f"SCORE : {score}", True, WHITE)
    screen.blit(txt, (30, 30))
    player_txt = small_font.render(f"Joueur : {player_name}", True, CYAN)
    screen.blit(player_txt, (30, 70))

    # --- ÉCRAN GAME OVER & CLASSEMENT MONDIAL ---
    if game_over:
        if not score_sent:
            send_score(player_name, score)
            leaderboard_data = fetch_leaderboard()
            score_sent = True

        # Panneau Game Over
        go_txt = font.render("GAME OVER - Appuie sur R", True, RED)
        screen.blit(go_txt, (WIDTH // 2 - go_txt.get_width() // 2, 100))

        # Affichage du classement mondial
        title_lb = font.render("--- CLASSEMENT MONDIAL ---", True, GOLD)
        screen.blit(title_lb, (WIDTH // 2 - title_lb.get_width() // 2, 180))

        for idx, entry in enumerate(leaderboard_data[:5]): # Top 5
            line = f"{idx + 1}. {entry.get('name', 'Anonyme')} : {entry.get('score', 0)} pts"
            lb_txt = font.render(line, True, WHITE)
            screen.blit(lb_txt, (WIDTH // 2 - lb_txt.get_width() // 2, 240 + idx * 40))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()