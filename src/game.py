import asyncio
import pygame
import pytmx
import pyscroll
from player import Player
from map import MapManager
from sound import Sound
from player import NPC
from ui import Button, draw_dialog

# ZQSD en plus des fleches, et Espace en plus de la fleche du haut pour sauter.
# On lit la position physique des touches (scancode) : dans le navigateur, le code
# de la touche suit le QWERTY. Les positions W A S D sont Z Q S D en AZERTY.
SCAN_KEYS={pygame.KSCAN_W:pygame.K_UP,
           pygame.KSCAN_A:pygame.K_LEFT,
           pygame.KSCAN_S:pygame.K_DOWN,
           pygame.KSCAN_D:pygame.K_RIGHT}

class Game :
    def __init__(self,screen):
        pygame.joystick.init()
        self.screen=screen
        self.paused=False
        self.menu_button=Button("Menu",(735,35),(100,36))

        self.joysticks=[pygame.joystick.Joystick(i) for i in range(pygame.joystick.get_count())]

        #Generate a player
        self.player=Player()
        self.sound=Sound()
        self.pressed1={}
        self.held=set()    # directions tenues avec ZQSD
        self.pressed2={}
        self.pressed3=[0,0]
        self.pressed4={'button0':False,
                       'button2':False,
                       'button2':False,
                       'button3':False
                       }
        self.map_manager=MapManager(self.screen,self.player,self.sound,self.pressed2)
        self.jumpy=[0,0]
        

    def handle_input(self):
        pressed = pygame.key.get_pressed()
        up = pressed[pygame.K_UP] or pygame.K_UP in self.held
        left = pressed[pygame.K_LEFT] or pygame.K_LEFT in self.held
        down = pressed[pygame.K_DOWN] or pygame.K_DOWN in self.held
        right = pressed[pygame.K_RIGHT] or pygame.K_RIGHT in self.held
        if self.map_manager.current_map == 'world_1' or self.map_manager.current_map == 'world_2' :



            if up and right or (self.pressed3[1]<0 and abs(1-self.pressed3[1])>=1.5 and self.pressed3[0]>0 and abs(1-self.pressed3[0])<=0.3):
                self.player.move_ur()
                self.player.change_animation('right')

            elif up and left or (self.pressed3[1]<0 and abs(1-self.pressed3[1])>=1.5 and self.pressed3[0]<0 and abs(1-self.pressed3[0])>=1.5):
                self.player.move_ul()
                self.player.change_animation('left')

            elif down and right or (self.pressed3[1]>0 and abs(self.pressed3[1]-1)<=0.3 and self.pressed3[0]>0 and abs(1-self.pressed3[0])<=0.3):
                self.player.move_dr()
                self.player.change_animation('right')
            
            elif down and left or (self.pressed3[1]>0 and abs(self.pressed3[1]-1)<=0.3 and self.pressed3[0]<0 and abs(1-self.pressed3[0])>=1.5):
                self.player.move_dl()
                self.player.change_animation('left')

            elif up or self.pressed3[1]<0 and abs(1-self.pressed3[1])>=1.5:
                self.player.move_up()
                self.player.change_animation('up')

            elif down or self.pressed3[1]>0 and abs(self.pressed3[1]-1)<=0.3:
                self.player.move_down()
                self.player.change_animation('down')


            elif right or self.pressed3[0]>0 and abs(1-self.pressed3[0])<=0.3:
                self.player.move_right()
                self.player.change_animation('right')


            elif left or self.pressed3[0]<0 and abs(1-self.pressed3[0])>=1.5:
                self.player.move_left()
                self.player.change_animation('left')


        elif self.map_manager.current_map == 'level_1' or self.map_manager.current_map == 'level_2' :

            
            if self.pressed1.get(pygame.K_RIGHT) or self.pressed3[0]==1:
                self.player.move_right()
                self.player.change_animation('right')
            elif self.pressed1.get(pygame.K_LEFT) or self.pressed3[0]==(-1.000030518509476):
                self.player.move_left()
                self.player.change_animation('left') 
     
            if self.pressed2.get(pygame.K_UP):
                if self.map_manager.current_map=='level_1':
                    self.check_jump()
                if self.map_manager.current_map=='level_2':
                    self.check_jump2()
                
                    
                

            
            
            
            if self.pressed4['button0']==True:

                if self.map_manager.current_map=='level_1':
                    self.check_jump()
                if self.map_manager.current_map=='level_2':
                    self.check_jump2()

            elif self.pressed4['button0']==True and self.player.feet.collidelist(self.map_manager.get_map().blockade) >-1:
                self.pressed4['button0']=True


    def check_jump(self):
        if self.player.feet.collidelist(self.map_manager.get_walls())>-1:
            self.jumpy[0]=self.player.position[1]
            self.jumpy[1]=0
        self.player.move_up_2()
        if self.player.feet.collidelist(self.map_manager.get_walls())<=-1:
            self.jumpy[1]=self.player.position[1]
            if abs(self.jumpy[0]-self.jumpy[1])>84 or self.player.feet.collidelist(self.map_manager.get_map().blockade)>-1:
                self.pressed2[1073741906]=False
                self.pressed4['button0']=False

    def check_jump2(self):
        for sprite in self.map_manager.get_group().sprites():
            if type(sprite) is NPC:
                if sprite.name=='buche':
                    if self.player.feet.collidelist(self.map_manager.get_walls())>-1 or sprite.feet.colliderect(self.player.rect):
                        self.jumpy[0]=self.player.position[1]
                        self.jumpy[1]=0
                    self.player.move_up_2()
                    if self.player.feet.collidelist(self.map_manager.get_walls())<=-1 or not sprite.feet.colliderect(self.player.rect):
                        self.jumpy[1]=self.player.position[1]
                        if abs(self.jumpy[0]-self.jumpy[1])>84 or self.player.feet.collidelist(self.map_manager.get_map().blockade)>-1:
                            self.pressed2[1073741906]=False
                            self.pressed4['button0']=False


    def update(self):
        self.map_manager.update2()
    


    def ask_level(self,events):
        """Fenetre "entrer dans le monde ?" : le jeu est en pause tant qu'elle est ouverte"""
        yes=Button("Oui (O)",(300,320))
        no=Button("Non (N)",(500,320))
        answer=None
        for event in events:
            if yes.clicked(event) or event.type==pygame.KEYDOWN and event.key in (pygame.K_o,pygame.K_y,pygame.K_RETURN):
                answer=True
            elif no.clicked(event) or event.type==pygame.KEYDOWN and event.key in (pygame.K_n,pygame.K_ESCAPE):
                answer=False

        if answer is None:
            self.map_manager.draw()
            draw_dialog(self.screen,f"Souhaitez-vous entrer dans le monde {self.map_manager.pending_level} ?",(yes,no))
            return

        if answer:
            self.map_manager.go_portal()
        else:
            self.player.move_back()
            self.player.update()
        self.map_manager.pending_level=None
        self.release_keys()

    def release_keys(self):
        # Les relachements de touches sont perdus pendant la pause
        self.pressed1.clear()
        self.pressed2.clear()
        self.held.clear()
        self.pressed3=[0,0]
        self.pressed4['button0']=False
        self.jumpy=[0,0]

    def pause_menu(self,events):
        """Menu pause. Renvoie True si le joueur veut revenir a l'accueil"""
        resume=Button("Reprendre",(300,320))
        home=Button("Accueil",(500,320))
        for event in events:
            if resume.clicked(event) or event.type==pygame.KEYDOWN and event.key==pygame.K_ESCAPE:
                self.paused=False
                self.release_keys()
            elif home.clicked(event):
                return True
        self.map_manager.draw()
        if self.paused:
            draw_dialog(self.screen,"Pause",(resume,home))
        return False

    async def run(self):
                """Renvoie True pour revenir a l'accueil, False pour quitter"""
                clock=pygame.time.Clock()
                # Loop oh the game
                running=True
                go_home=False

                while running:
                    if self.paused:
                        events=pygame.event.get()
                        go_home=self.pause_menu(events)
                        running=not go_home and not any(event.type==pygame.QUIT for event in events)
                        pygame.display.flip()
                        clock.tick(60)
                        await asyncio.sleep(0)
                        continue

                    if self.map_manager.pending_level:
                        events=pygame.event.get()
                        running=not any(event.type==pygame.QUIT for event in events)
                        self.ask_level(events)
                        pygame.display.flip()
                        clock.tick(60)
                        await asyncio.sleep(0)
                        continue

                    self.player.save_location()
                    self.handle_input()
                    self.update()
                    self.map_manager.draw()
                    self.menu_button.draw(self.screen)
                    pygame.display.flip()
                    for event in pygame.event.get():
                        if self.menu_button.clicked(event) or event.type==pygame.KEYDOWN and event.key==pygame.K_ESCAPE:
                            self.paused=True
                            continue

                        if event.type==pygame.QUIT:
                            running=False    


                        elif event.type==pygame.JOYBUTTONDOWN:

                            if self.player.feet.collidelist(self.map_manager.get_walls()) <=-1:
                                self.pressed4['button0']=False
                                self.pressed4['button1']=False
                                self.pressed4['button2']=False
                                self.pressed4['button3']=False

                            elif abs(self.jumpy[0]-self.jumpy[1])<=84:
                                if pygame.joystick.Joystick(0).get_button(0):
                                    self.pressed4['button0']=True
                                    if self.map_manager.current_map=='level_1' or self.map_manager.current_map=='level_2':
                                        self.sound.mario_jump.play()
                                elif pygame.joystick.Joystick(0).get_button(1):
                                    self.pressed4['button1']=True
                                elif pygame.joystick.Joystick(0).get_button(2):
                                    self.pressed4['button2']=True
                                elif pygame.joystick.Joystick(0).get_button(3):
                                    self.pressed4['button3']=True

                                if self.player.feet.collidelist(self.map_manager.get_level())>-1:
                                    if pygame.joystick.Joystick(0).get_button(0):
                                        lambda:[self.map_manager.go_portal()]

                            for sprites in self.map_manager.get_group().sprites(): 
                                if type(sprites) is NPC:
                                        if sprites.name=='buche':
                                            if sprites.feet.colliderect(self.player.rect):
                                                self.pressed4['button0']=True
                                                if self.map_manager.current_map=='level_1' or self.map_manager.current_map=='level_2':
                                                    self.sound.mario_jump.play()

                        elif event.type==pygame.JOYBUTTONUP:
                            self.pressed4['button0']=False
                            self.pressed4['button1']=False
                            self.pressed4['button2']=False
                            self.pressed4['button3']=False
                            self.jumpy=[0,0]

                        elif event.type==pygame.JOYAXISMOTION:
                            if event.axis<2:
                                self.pressed3[event.axis]=event.value


                        if event.type in (pygame.KEYDOWN,pygame.KEYUP):
                            key=SCAN_KEYS.get(event.scancode,event.key)
                            if event.scancode in SCAN_KEYS:
                                if event.type==pygame.KEYDOWN:
                                    self.held.add(key)
                                else:
                                    self.held.discard(key)
                            if event.scancode==pygame.KSCAN_SPACE:
                                key=pygame.K_UP

                        if self.map_manager.current_map == 'level_1' or self.map_manager.current_map == 'level_2' :

                            if event.type ==pygame.KEYDOWN:

                                self.pressed1[key]=True

                                if self.player.feet.collidelist(self.map_manager.get_walls()) <=-1:
                                    self.pressed2[key]=False
                                    


                                elif abs(self.jumpy[0]-self.jumpy[1])<=84:
                                    self.sound.mario_jump.play()
                                    self.pressed2[key]=True
                                
                                for sprites in self.map_manager.get_group().sprites():
                                    if type(sprites) is NPC:
                                        if sprites.name=='buche':
                                            if sprites.feet.colliderect(self.player.rect):
                                                self.pressed2[key]=True

                            elif event.type==pygame.KEYUP:
                                self.pressed1[key]=False
                                self.pressed2[key]=False
                                self.jumpy=[0,0]

                            

    
                    clock.tick(60)
                    # Rend la main au navigateur a chaque image
                    await asyncio.sleep(0)

                return go_home
