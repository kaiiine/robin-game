from dataclasses import dataclass
import pygame,pytmx,pyscroll
from player import NPC
from sound import Sound
import physics



@dataclass
class Portal:
    from_world:str
    origin_point:str
    target_world:str
    teleport_point:str

@dataclass
class Map:
    name: str
    walls: list[pygame.Rect]
    ceiling: list[pygame.Rect]
    bad: list[pygame.Rect]
    blockade: list[pygame.Rect]
    level: list[pygame.Rect]
    group: pyscroll.PyscrollGroup
    tmx_data:pytmx.TiledMap
    portal:list[Portal]
    npc: list[NPC]


class MapManager:
    def  __init__(self,screen,player,sound):
        self.maps={}
        self.screen=screen
        self.player=player
        self.sound=sound
        self.move_forward={"move":False}
        self.pending_level=None
        self.current_map="world_1"
        self.register_map("world_1",portal=[
            Portal(from_world='world_1',origin_point='enter.level_1',target_world='level_1',teleport_point='spawn.enter.level_1'),
            Portal(from_world='world_1',origin_point='enter.world_2',target_world='world_2',teleport_point='spawn.enter.world_2')
        ], npc=[
            
        ])
        self.register_map("level_1",portal=[
            Portal(from_world='level_1',origin_point='enter.level_1',target_world='level_1',teleport_point='spawn.enter.level_1'),
            Portal(from_world='level_1',origin_point='exit.level_1',target_world='world_1',teleport_point='spawn.exit.level_1')
        ], npc=[
            NPC("boss",nb_points=2),
            NPC("paul",nb_points=2)
        ])
        self.register_map("world_2",portal=[
            Portal(from_world='world_2',origin_point='exit.world_2',target_world='world_1',teleport_point='spawn.exit.world_1'),
            Portal(from_world='world_2',origin_point='enter.level_2',target_world='level_2',teleport_point='spawn.enter.level_2')
        ], npc=[

        ])
        self.register_map('level_2',portal=[
            Portal(from_world='level_2',origin_point='enter.level_2',target_world='level_2',teleport_point='spawn.enter.level_2'),
            Portal(from_world='level_2',origin_point='exit.level_2',target_world='world_2',teleport_point='spawn.exit.level_2')
        ], npc=[
            NPC("buche",nb_points=2),
            NPC("paul",nb_points=2),
            NPC("paul1",nb_points=2),
            NPC("boss",nb_points=2),
            NPC("boss1",nb_points=2)
        ])

        
        self.teleport_player("player")
        self.teleport_npc()

    
    def go_portal(self):
         #Portals
        for portals in self.get_map().portal:

            if portals.from_world==self.current_map:
                point=self.get_object(portals.origin_point)
                rect=pygame.Rect(point.x,point.y,point.width,point.height)

                if self.player.feet.colliderect(rect):
                    copy_portal=portals
                    self.current_map=portals.target_world
                    self.teleport_player(portals.teleport_point)


    def is_level(self):
        return self.current_map in ('level_1','level_2')

    def check_collision(self):
        """Carte de choix des niveaux (world_1 et world_2)"""
        for sprite in self.get_group().sprites():
            if sprite.feet.collidelist(self.get_walls()) >-1:
                sprite.move_back()

            if sprite.feet.collidelist(self.get_level()) <= -1:
                self.go_portal()
            if sprite.feet.collidelist(self.get_level()) > -1 :
                for obj in self.get_map().tmx_data.objects:
                    if obj.name=="enter.level_1":
                        self.text_level(1)
                    elif obj.name=="enter.level_2":
                        self.text_level(2)

    # ---------- Niveaux : plateforme ----------

    def get_npcs(self,name):
        return [npc for npc in self.get_map().npc if npc.name==name]

    def reset_log(self):
        self.move_forward["move"]=False
        for log in self.get_npcs('buche'):
            log.teleport_spawn0()
            log.update()

    def die(self):
        self.sound.mario_death.play()
        self.reset_log()
        self.teleport_player(f'spawn.enter.{self.current_map}')
        self.player.update()

    def update_level(self,controls):
        level=self.get_map()
        player=self.player

        # Les ennemis et la buche bougent en premier
        floors=[(r.left,r.top,r.right,None) for r in level.walls+level.blockade]
        for npc in level.npc:
            before=list(npc.position)
            if npc.name=='buche':
                npc.speed=0.3 if npc.feet.collidelist(level.walls)>-1 else 1
                if self.move_forward["move"]:
                    npc.move()
                # le personnage pose sur la buche est transporte avec elle
                if player.ground is npc:
                    physics.move_x(player,npc.position[0]-before[0],level.blockade)
                    player.position[1]+=npc.position[1]-before[1]
                x,y=npc.position
                floors.append((x,y+physics.BOTTOM-physics.FEET_HEIGHT,x+32,npc))
            else:
                npc.speed=2 if npc.name in ('paul','paul1') else 1
                npc.move()

        if physics.step(player,*controls,floors,level.blockade,level.ceiling):
            self.sound.mario_jump.play()
        if player.ground is not None:
            self.move_forward["move"]=True

        self.get_group().update()

        # Pieges et ennemis
        if player.feet.collidelist(level.bad)>-1:
            return self.die()
        for npc in level.npc:
            if npc.name!='buche' and npc.feet.colliderect(player.rect):
                return self.die()

        # Zones de sortie, et zone sous la carte (chute)
        zone=player.feet.collidelist(level.level)
        lowest=max(r.bottom for r in level.walls+level.blockade)
        if zone>-1:
            name=self.current_map
            self.reset_log()
            self.go_portal()
            if self.current_map==name:
                self.sound.mario_death.play()
            player.update()
        elif player.position[1]>lowest+250:
            self.die()

    def text_level(self,num):
        # La question est affichee par la boucle de jeu (Game.ask_level)
        self.pending_level=num

    def teleport_player(self,name):
        point=self.get_object(name)
        self.player.position[0]=point.x
        self.player.position[1]=point.y
        self.player.save_location()
        physics.reset(self.player)

    """
    def teleport_teleporter(self):
        self.teleporter.move_ur()
        self.teleporter.position[0]=self.player.position[0]
        self.teleporter.position[1]=self.player.position[1]
        self.player.save_location()
    """
    




    def register_map(self,name,portal=[],npc=[],geom=[]):
        #Chargement de la carte
        tmx_data=pytmx.util_pygame.load_pygame(f"../map/{name}.tmx")
        map_data=pyscroll.data.TiledMapData(tmx_data)
        map_layer=pyscroll.orthographic.BufferedRenderer(map_data,self.screen.get_size())
        map_layer.zoom=2
        

        #groupe de calques
        group=pyscroll.PyscrollGroup(map_layer=map_layer,default_layer=5)
        group.add(self.player)
        #group.remove(self.player)

        for npcs in npc:
            group.add(npcs)


        #Collisions
        walls=[]
        level=[]
        ceiling=[]
        bad=[]
        blockade=[]

        for obj in tmx_data.objects:
            if obj.type=='collision':
                walls.append(pygame.Rect(obj.x,obj.y,obj.width,obj.height))

            elif obj.type=='level':
                level.append(pygame.Rect(obj.x,obj.y,obj.width,obj.height))
            
            elif obj.type=='ceiling':
                ceiling.append(pygame.Rect(obj.x,obj.y,obj.width,obj.height))

            elif obj.type=='bad':
                bad.append(pygame.Rect(obj.x,obj.y,obj.width,obj.height))
            
            elif obj.type=='blockade':
                blockade.append(pygame.Rect(obj.x,obj.y,obj.width,obj.height))

        #Créerun objet map
        self.maps[name]=Map(name,walls,ceiling,bad,blockade,level,group,tmx_data,portal,npc)


    def get_map(self): return self.maps[self.current_map]

    def get_group(self): return self.get_map().group

    def get_walls(self): return self.get_map().walls

    def get_ceiling(self): return self.get_map().ceiling

    def get_bad(self): return self.get_map().bad

    def get_level(self): return self.get_map().level

    def get_object(self,name): return self.get_map().tmx_data.get_object_by_name(name)


    def teleport_npc(self):
        for map in self.maps:
            map_data=self.maps[map]
            npc=map_data.npc

            for npcs in npc:
                npcs.load_points(map_data.tmx_data)
                npcs.teleport_spawn()



    def draw(self):
        self.get_group().draw(self.screen)
        self.get_group().center(self.player.rect.center)

    def update2(self,controls):
        if self.is_level():
            self.update_level(controls)
        else:
            self.get_group().update()
            self.check_collision()
