import asyncio
import pygame
import pytmx
import pyscroll
from player import Player
from map import MapManager
from sound import Sound
from player import NPC
from ui import Button, draw_dialog

# ZQSD en plus des fleches, et Espace en plus de la fleche du haut pour sauter
LEVEL_KEYS={pygame.K_z:pygame.K_UP,
            pygame.K_q:pygame.K_LEFT,
            pygame.K_s:pygame.K_DOWN,
            pygame.K_d:pygame.K_RIGHT,
            pygame.K_SPACE:pygame.K_UP}

class Game :
    def __init__(self,screen):
        pygame.joystick.init()
        self.screen=screen

        self.joysticks=[pygame.joystick.Joystick(i) for i in range(pygame.joystick.get_count())]

        #Generate a player
        self.player=Player()
        self.sound=Sound()
        self.pressed1={}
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
        up = pressed[pygame.K_UP] or pressed[pygame.K_z]
        left = pressed[pygame.K_LEFT] or pressed[pygame.K_q]
        down = pressed[pygame.K_DOWN] or pressed[pygame.K_s]
        right = pressed[pygame.K_RIGHT] or pressed[pygame.K_d]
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
        self.pressed1.clear()
        self.pressed2.clear()

    async def run(self):
                clock=pygame.time.Clock()
                # Loop oh the game
                running=True

                while running:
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
                    pygame.display.flip()
                    for event in pygame.event.get():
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


                        if self.map_manager.current_map == 'level_1' or self.map_manager.current_map == 'level_2' :
                            if event.type in (pygame.KEYDOWN,pygame.KEYUP):
                                key=LEVEL_KEYS.get(event.key,event.key)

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

