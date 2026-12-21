"""Nova Squadron: second art direction. High-contrast hard-SF fleet combat.
Designed metal facets, white interceptor armor, crimson hostile vessels, and a
layered violet/blue stellar atmosphere with a luminous planetary horizon."""
import os,sys,math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tools/devkit/art'))
from kit import *

art=Art()
art.region('bg',1,607); art.region('spr',608,1023)
for idx,name,col in [
 (97,'HUD','101329'),(98,'PANEL_EDGE','5473a0'),(99,'HUD_DIM','99b6d4'),(100,'HUD_TRACK','2c3353'),
 (101,'SHOT','56efff'),(102,'THREAT','ff5a35'),(103,'HUD_WHITE','f0f7ff'),(104,'HUD_GOLD','ffc067'),
 (105,'SHOT_HALO','237bcb'),(106,'THREAT_HALO','8c2849'),(107,'GLINT','fff0a3'),(108,'HUD_ACCENT','8062dd'),
 (109,'PICKUP','57fac3'),(110,'PICKUP_HALO','166d68'),(111,'BEAM_CORE','efc6ff'),(112,'BEAM_HALO','be55ed'),(113,'ROCKET_TRAIL','f69143'),(114,'DRONE_FIRE','ffd86b'),(115,'DECK_DARK','202439'),(116,'DECK_METAL','455b76'),(117,'DECK_BEVEL','8195aa'),(118,'DECK_PANEL','30394e'),(119,'DECK_STRIPE','ca8650'),(120,'HULL_EDGE','151226'),(121,'HULL_DARK','383b51'),(122,'HULL_STEEL','657087'),(123,'HULL_LIGHT','a8b3bc'),(124,'HULL_TRIM','b6374d'),(125,'HULL_RED','f27865'),(126,'HULL_CORE','ffd08a')]:
    art.color(idx,col,name)
art.color(200,'111a30','GLASS')

# Palettes by material and depth. Background hues are saturated but their values
# stay below projectile cores and the white ceramic armor of the player.
space=art.palette(1,{'nebula':['111333','1c1c46','2c2658','453565','654575','865b86'],
                     'star':['6279ab','9cb5d9','e0eafa'],
                     'planet':['0e203a','1b3253','294970','41668a','668cac','92bdcf']})
fleet=art.palette(2,{'metal':['121b38','263653','405775','587494','7790a7'],
                     'light':['224b72','4379a3','8abbda'],'red':['703e68','b97586']})
title=art.palette(3,{'metal':['1b285c','3555a2','6e9edc','b9e5fb','f1fbff'],
                     'gold':['9b4e37','f0a54d','ffedb3'],'edge':'080f27','shade':'1d244c'})
near=art.palette(4,{'stars':['3c5287','7fa2db','cfecff']})
ship=art.sprite_palette(0,{'edge':'10172c','armor':['334360','5d7898','92acc5','c4d9df','f4faf6'],
                           'gunmetal':['1c2a45','334e72','4b7095'],'glass':['0d598b','46bfec','b0fcff'],
                           'stripe':['a54c39','ffae55'],'hot':'ffffff'})
enemy=art.sprite_palette(1,{'edge':'151226','steel':['343048','59536b','88859c','b3b8c2','e1dce0'],
                            'crimson':['5a203a','96374b','ce4f4c','f78568'],
                            'reactor':['a13132','f07232','ffbf62','fff4b8'],'shadow':'29243c'})
jet=art.sprite_palette(4,{'blue':['10418b','2178db','35c9ff','a7ffff'],'hot':'ffffff'})
art.gradient('void',['070921','19193c','090e24'],y0=0,y1=223)

# A broad dust cloud is computed from smooth overlapping, elongated volumes;
# quantized into designed color clusters at actual console resolution.
bg=Img(256,224)
for y in range(224):
    for x in range(256):
        # A diagonal stellar cloud, with broad irregular gas lobes.
        # Backdrop is fixed at infinity during this sortie: no repeat seam.
        center=36+x*.36+16*math.sin(x*.025)+7*math.cos(x*.071)
        contour=27+12*math.sin(x*.044+1.6)
        dist=abs(y-center)
        val=1-dist/(contour+28)
        val+=.17*math.sin(x*.066+y*.105)+.11*math.cos(x*.084-y*.061)
        val+=.05*math.sin(x*.17+y*.13)
        if val>.10:
            q=max(0,min(5,int(val*5.1)))
            bg.pset(x,y,space.nebula[q])
        elif .05<val<=.10 and (x+y)%3==0:
            bg.pset(x,y,space.nebula[0])
stars(bg,space.star,density=.0026,seed=21)

# Planetary horizon: huge blue world with bright atmosphere and curved storm bands.
# Dark side is on the bottom; a thin luminous limb gives the vista scale.
cx,cy,R=123,253,127
P=space.planet
for y in range(123,224):
    for x in range(256):
        dx,dy=x+.5-cx,y+.5-cy
        d=math.hypot(dx,dy)
        if R<d<R+2.4:
            bg.pset(x,y,P[4] if d<R+1.3 else P[2]); continue
        if d>=R:continue
        zz=math.sqrt(max(0,1-(d/R)**2))
        light=max(0,min(1,(-dy*.45-dx*.33)/R+zz*.38))
        bands=(math.sin(dy*.19+.8*math.sin(dx*.036)+.4*math.sin(dx*.12)) + .5*math.sin(dy*.44+dx*.03))/1.5
        v=max(0,min(4,int(light*3.7+bands*.85)))
        if R-d<2.7:v=5
        elif R-d<5:v=max(3,v)
        bg.pset(x,y,P[v])
art.scene('field',bg,pal=space,at=(0,0))

# Distant battlecruisers are long and visually different from the enemy craft.
# The nearest is an off-angle capital ship with separate armor, prow, windows and
# afterburners, but contrast stays low so it is clearly scenery.
mid=Img(256,224)
def distant(im,x,y,scale):
    M=fleet.metal; L=fleet.light
    def poly(pts,c):im.poly([(x+round(a*scale),y+round(b*scale))for a,b in pts],c)
    def line(x0,y0,x1,y1,c):im.line(x+round(x0*scale),y+round(y0*scale),x+round(x1*scale),y+round(y1*scale),c)
    poly([(0,17),(10,10),(33,9),(42,2),(70,0),(89,4),(104,10),(112,13),(104,17),(86,21),(46,23),(22,26),(4,23)],M[0])
    poly([(5,17),(15,11),(34,11),(45,4),(69,2),(89,6),(103,11),(108,13),(83,15),(52,16),(26,22),(8,21)],M[2])
    poly([(18,12),(38,10),(48,5),(70,3),(89,7),(97,10),(62,11),(35,14)],M[3])
    poly([(20,19),(44,15),(81,14),(104,14),(85,18),(45,22),(25,24)],M[1])
    poly([(46,5),(53,1),(65,1),(70,6)],M[4])
    line(50,3,62,3,L[2])
    for xx in range(24,82,7):line(xx,16,xx+3,16,L[1])
    for yy in (17,21):line(2,yy,10,yy,L[0])
distant(mid,21,32,.86)
distant(mid,136,82,.51)
distant(mid,196,17,.4)
art.scene('fleet',mid,pal=fleet,at=(32,0))
s=Img(256,224);stars(s,near.stars,density=.0014,seed=31)
art.scene('near',s,pal=near,at=(64,0))

# INTERCEPTOR: narrow 40x24 side-profile with distinct ceramic/metal planes.
# A 32x32 main sprite and eight-pixel nose keep the gameplay anchor unchanged.
S=ship.armor; D=ship.gunmetal; C=ship.glass; X=ship.stripe
craft=Img(40,32)
def poly(pts,c):craft.poly(pts,c)
# aft vertical stabilizer, long forward-swept blade wing, lower weapon pylon
poly([(3,11),(7,8),(9,2),(13,1),(18,9),(28,8),(33,12),(40,15),(40,17),(31,19),(24,20),(16,24),(11,30),(7,28),(9,20),(1,20),(0,16)],ship.edge)
poly([(7,10),(10,3),(13,3),(17,10),(25,10),(20,14),(10,14)],S[1])
poly([(9,9),(11,4),(13,4),(16,10),(12,11)],S[3])
poly([(11,20),(24,19),(18,24),(13,28),(9,28),(12,23)],S[0])
poly([(12,20),(23,19),(18,23),(13,26),(11,26)],S[2])
# fuselage: forward cockpit, beveled nose, dark air intake
poly([(2,12),(11,10),(24,10),(30,12),(37,14),(40,16),(35,18),(26,19),(11,21),(3,20)],S[1])
poly([(3,12),(12,11),(24,11),(31,13),(38,15),(35,16),(24,16),(11,17),(3,16)],S[3])
poly([(11,11),(23,11),(30,13),(35,14),(24,14),(14,15)],S[4])
poly([(3,17),(12,17),(24,16),(35,16),(39,16),(34,18),(24,19),(11,20),(3,19)],S[0])
poly([(16,13),(22,11),(28,12),(31,14),(26,16),(16,16),(14,15)],D[0])
poly([(17,13),(22,12),(27,13),(29,14),(25,15),(17,15)],C[1])
craft.line(20,12,26,13,C[2]);craft.line(17,15,25,15,C[0])
# mechanical details and contrasting red-orange mission markings
craft.rect(4,13,7,6,D[0]);craft.rect(5,14,5,2,D[2]);craft.line(6,14,9,14,S[3])
craft.rect(7,17,5,1,S[2]);craft.rect(10,12,2,5,X[0]);craft.line(11,12,11,15,X[1])
craft.line(12,18,19,18,D[2]);craft.pset(21,17,S[4]);craft.pset(24,18,S[2])
craft.line(29,17,35,17,S[2]);craft.pset(37,15,S[4]);craft.pset(39,16,S[2])
# long pylon, vent slots and an exposed forward barrel
craft.rect(13,22,10,3,D[0]);craft.rect(14,22,9,1,S[2]);craft.rect(20,23,8,1,D[1]);craft.pset(28,23,S[3])
craft.line(13,24,17,24,X[1]);craft.rect(2,14,3,4,C[0]);craft.rect(2,15,2,2,C[2])
# Each four-frame main tile varies only the small exhaust and vents, silhouette stable.
for i,trail in enumerate([3,5,4,2]):
    im=craft.copy()
    im.poly([(0,13),(3,14),(3,18),(0,18),(0,16)],C[0])
    im.rect(0,15,2,2,C[2]); im.pset(1,15,ship.hot)
    im.pset(8,17,S[3 if i%2 else 2])
    art.sprite('hero%d'%i,im.crop(0,0,32,32),pal=ship,region='spr')
art.sprite('hero_nose',craft.crop(32,12,8,8),pal=ship,region='spr')
# additive luminous engine halo and exhaust, separate from physical hull
for i,length in enumerate([10,14,12,8]):
    im=Img(16,16)
    J=jet.blue
    im.poly([(15,5),(15-length,8),(15,11)],J[0]);im.poly([(15,6),(15-length+3,8),(15,10)],J[1])
    im.poly([(15,7),(15-length+5,8),(15,9)],J[2]);im.line(15-length+6,8,15,8,J[3]);im.pset(15,8,jet.hot)
    art.sprite('exhaust%d'%i,im,pal=jet,region='spr')

# Wingman: compact armed interceptors with ceramic wings and cyan exhaust.
d=Img(16,16)
d.poly([(0,5),(4,2),(8,4),(15,8),(8,12),(4,14),(0,11)],ship.edge)
d.poly([(1,6),(4,3),(8,5),(14,8),(8,11),(4,13),(1,10)],S[2])
d.poly([(3,4),(7,5),(12,8),(5,7)],S[4])
d.poly([(3,12),(7,11),(12,8),(5,9)],S[1])
d.poly([(5,6),(10,7),(12,8),(10,9),(5,10)],S[3])
d.rect(6,7,4,2,C[1]);d.pset(8,7,C[2]);d.rect(1,7,2,2,X[1]);d.pset(0,8,X[1])
art.sprite('drone',d,pal=ship,region='spr')

# Scout: needle-shaped blade with crimson angular armor and hot center.
E=enemy.steel; A=enemy.crimson; G=enemy.reactor
sc=Img(16,16)
sc.poly([(0,8),(5,6),(7,1),(12,3),(14,5),(16,8),(14,11),(12,13),(7,15),(5,10)],enemy.edge)
sc.poly([(2,8),(6,6),(8,3),(12,4),(13,6),(14,8),(13,10),(12,12),(8,13),(6,10)],A[2])
sc.poly([(2,8),(8,6),(12,7),(14,8),(12,9),(8,10)],E[3])
sc.line(8,6,12,7,E[4]);sc.rect(7,7,3,2,A[0]);sc.pset(7,7,G[3]);sc.rect(14,7,2,2,G[2])
art.sprite('scout',sc,pal=enemy,region='spr')

# Armored gunboat: broad wedge with diagonal wings, paired gun barrels and black vents.
g=Img(32,32)
g.poly([(0,15),(5,10),(10,8),(13,2),(22,1),(30,6),(32,14),(32,19),(30,26),(22,31),(13,30),(10,24),(5,22),(0,17)],enemy.edge)
g.poly([(2,15),(7,11),(12,9),(15,4),(22,3),(28,7),(30,15),(30,18),(28,25),(22,29),(15,28),(12,23),(7,21),(2,17)],E[1])
g.poly([(11,10),(16,5),(24,5),(28,9),(25,13),(15,13)],A[2]);g.line(16,5,23,5,A[3])
g.poly([(11,22),(16,27),(24,27),(28,23),(25,19),(15,19)],A[1])
g.poly([(3,15),(12,11),(22,12),(29,15),(29,17),(22,20),(12,21),(3,17)],E[2])
g.poly([(4,15),(13,12),(22,13),(26,15),(12,16)],E[4])
g.poly([(9,15),(17,13),(22,15),(20,18),(12,18)],enemy.shadow);g.rect(12,15,5,2,G[2]);g.pset(13,15,G[3])
for yy in (9,21):
    g.rect(3,yy,10,3,E[0]);g.rect(3,yy,9,1,E[3]);g.rect(1,yy+1,3,1,G[1])
for yy in (13,18):g.rect(27,yy,5,3,G[0]);g.rect(29,yy+1,3,1,G[2])
art.sprite('gunboat',g,pal=enemy,region='spr')

# Distinct fast assault fighter, carrier, mine and floor/ceiling battery.
f=Img(16,16)
f.poly([(0,8),(6,5),(10,0),(15,0),(13,6),(15,8),(13,10),(15,15),(10,15),(6,11)],enemy.edge)
f.poly([(1,8),(8,6),(11,2),(13,2),(11,7),(14,8),(11,9),(13,13),(11,13),(8,10)],A[2])
f.line(2,8,12,8,E[4]);f.rect(5,7,3,2,G[2]);f.pset(14,8,G[3])
art.sprite('interceptor',f,pal=enemy,region='spr')
m=Img(16,16)
m.poly([(0,4),(4,1),(12,1),(15,4),(15,12),(12,15),(4,15),(0,12)],enemy.edge)
m.rect(2,4,12,8,E[2]);m.rect(4,2,8,3,A[2]);m.rect(4,11,8,3,A[2])
m.rect(3,6,10,4,E[0]);m.rect(5,7,6,2,G[1]);m.pset(7,7,G[3]);m.line(2,4,12,4,E[4])
art.sprite('carrier',m,pal=enemy,region='spr')
m=Img(8,8)
m.poly([(0,4),(2,2),(4,0),(6,2),(7,4),(6,6),(4,7),(2,6)],enemy.edge)
m.rect(2,2,4,4,A[2]);m.rect(3,3,2,2,G[3]);m.pset(0,4,E[4]);m.pset(4,0,E[4]);m.pset(7,4,E[4])
art.sprite('mine',m,pal=enemy,region='spr')
t=Img(16,16)
t.poly([(0,15),(0,11),(4,9),(4,5),(8,2),(13,5),(13,10),(15,12),(15,15)],enemy.edge)
t.rect(2,12,12,3,E[1]);t.poly([(4,10),(5,6),(8,4),(12,6),(12,10)],E[2])
t.line(5,6,11,6,E[4]);t.rect(1,3,7,3,A[2]);t.rect(0,3,6,1,E[3]);t.pset(8,7,G[3])
art.sprite('turret',t,pal=enemy,region='spr')

# Reusable original campaign components: rock debris and five distinct boss systems.
rock=Img(16,16)
rock.poly([(1,6),(5,1),(11,2),(15,6),(14,11),(9,15),(3,13),(0,10)],enemy.edge)
rock.poly([(2,6),(5,2),(11,3),(14,7),(12,11),(8,14),(4,12),(1,9)],E[1])
rock.poly([(2,6),(5,2),(9,4),(6,7),(3,8)],E[3]);rock.poly([(9,4),(13,6),(11,11),(7,10)],E[0])
rock.line(4,10,8,12,E[2]);rock.pset(11,5,E[4])
art.sprite('rock',rock,pal=enemy,region='spr')
for name in ('quarry','tempest','leviathan','forge','meridian'):
    pod=Img(16,16)
    if name=='quarry':
        pod.poly([(0,3),(13,3),(15,7),(15,13),(3,15),(0,11)],enemy.edge)
        pod.rect(2,4,11,9,E[2]);pod.line(2,4,12,4,E[4]);pod.rect(1,7,7,4,A[2]);pod.rect(1,8,4,2,G[2])
    elif name=='tempest':
        pod.poly([(0,8),(5,1),(12,1),(15,8),(12,15),(5,15)],enemy.edge)
        pod.poly([(2,8),(6,2),(11,2),(14,8),(11,13),(6,13)],E[2]);pod.rect(4,6,7,4,A[2]);pod.rect(6,7,3,2,G[3])
    elif name=='leviathan':
        pod.poly([(0,8),(4,3),(15,1),(15,15),(4,13)],enemy.edge)
        pod.poly([(1,8),(6,4),(14,3),(14,12),(6,12)],E[3])
        for j in range(4,14,3):pod.line(j,4,j-2,11,A[1])
        pod.pset(1,8,G[3])
    elif name=='forge':
        pod.poly([(0,1),(9,1),(15,5),(15,11),(9,15),(0,15),(0,11),(8,10),(8,6),(0,5)],enemy.edge)
        pod.poly([(1,2),(9,2),(13,6),(13,10),(9,13),(1,13),(1,11),(9,10),(9,5),(1,4)],A[2])
        pod.line(1,2,8,2,E[4]);pod.line(1,13,8,13,E[3]);pod.pset(10,7,G[2])
    else:
        pod.poly([(0,8),(4,2),(12,0),(15,5),(15,11),(12,15),(4,13)],enemy.edge)
        pod.poly([(2,8),(5,3),(11,2),(14,6),(14,10),(11,13),(5,12)],E[3])
        pod.rect(4,5,8,6,A[1]);pod.rect(6,6,4,4,G[1]);pod.rect(7,7,2,2,G[3])
    art.sprite(name,pod,pal=enemy,region='spr')

# BASTION: an elongated armored cruiser viewed in profile, bow at left and
# engine deck at right. The central keel is the original boss collision core.
# The silhouette is 80px wide with a 64px high tower/keel; it occupies six
# 32px hardware sections (the two right sections contain only short exhausts).
b=Img(96,64)
def bp(pts,c):b.poly(pts,c)
# Main long silhouette: a knifelike prow, bulky machinery at the stern and a
# raised bridge behind the armored main battery. Distinct asymmetric profile.
bp([(0,32),(8,25),(21,21),(30,18),(39,17),(43,8),(48,5),(48,0),(52,0),(55,9),(65,10),(70,17),(76,22),(81,24),(81,43),(73,48),(60,49),(53,58),(44,63),(36,59),(34,49),(19,45),(6,40),(0,36)],enemy.edge)
bp([(2,33),(9,27),(22,23),(31,20),(41,19),(45,10),(50,7),(56,11),(64,12),(68,19),(75,24),(79,26),(79,41),(71,46),(59,47),(51,56),(44,60),(38,56),(36,47),(20,43),(8,38),(2,35)],E[1])
# Red dorsal armor is an actual narrow panel along the long forward deck.
bp([(9,28),(22,24),(33,21),(46,21),(52,26),(43,30),(20,32)],A[1])
bp([(12,27),(24,24),(35,22),(46,22),(48,25),(37,26),(20,30)],A[3])
# Long metallic hull, bright front bevel and dark underside.
bp([(3,33),(17,28),(34,26),(48,25),(64,23),(75,26),(79,31),(73,37),(55,42),(34,42),(18,39),(7,37)],E[2])
bp([(4,32),(17,29),(35,27),(49,26),(62,25),(72,27),(76,30),(53,31),(35,32),(17,34)],E[4])
bp([(5,35),(18,35),(36,33),(56,32),(76,31),(78,34),(69,38),(55,41),(34,41),(18,38)],E[0])
# Upper bridge, slender antenna, slanted armored command cabin.
bp([(41,19),(45,9),(50,6),(56,11),(64,12),(68,20),(63,23),(48,23)],enemy.shadow)
bp([(44,18),(47,10),(51,8),(57,12),(63,13),(65,19),(60,21),(48,21)],E[3])
bp([(47,15),(50,11),(55,12),(60,14),(60,17),(50,18)],E[0])
for xx,yy in [(50,13),(53,13),(56,14)]:b.rect(xx,yy,2,2,G[2])
b.line(50,7,50,1,E[4]);b.pset(51,0,G[3]);b.line(56,12,62,13,E[4])
# Mechanical side trenches and inset access panels, separate gun barrels.
bp([(14,33),(23,30),(42,29),(52,31),(49,36),(28,38),(17,37)],enemy.shadow)
b.rect(24,31,22,5,E[0]);b.rect(25,31,20,1,E[3])
for xx in range(26,44,4):b.rect(xx,32,2,2,G[1]);b.pset(xx,32,G[2])
for xx,yy in [(16,22),(30,18),(24,40),(40,45)]:
    b.rect(xx,yy,10,4,enemy.shadow);b.rect(xx+1,yy,8,1,E[3]);b.rect(xx-5,yy+1,7,2,E[0]);b.line(xx-5,yy+1,xx,yy+1,E[2])
# Ventral fin / radiator deck, bright red armor and a pale separator stripe.
bp([(26,43),(39,42),(54,41),(63,44),(54,49),(48,56),(44,60),(38,55),(36,46)],A[0])
bp([(34,44),(44,43),(52,44),(53,48),(47,54),(43,55),(39,51)],A[2])
b.line(38,44,49,43,A[3]);b.line(41,52,46,50,E[2])
for xx,yy in [(23,24),(32,22),(46,40),(51,39)]:b.rect(xx,yy,3,2,A[2]);b.pset(xx,yy,E[4])
# Twin engine pods: slatted exchange plates and brilliant exhausts at the stern.
for yy in (20,36):
    bp([(59,yy+2),(65,yy),(73,yy+1),(80,yy+4),(80,yy+11),(73,yy+13),(65,yy+12),(59,yy+10)],enemy.shadow)
    bp([(61,yy+3),(66,yy+1),(73,yy+2),(77,yy+5),(77,yy+9),(72,yy+11),(66,yy+10),(61,yy+8)],E[2])
    b.line(66,yy+2,73,yy+3,E[4]);b.rect(65,yy+5,9,4,E[0])
    for xx in range(66,73,2): b.line(xx,yy+5,xx,yy+7,E[3])
    b.rect(76,yy+5,5,5,G[0]);b.rect(78,yy+6,6,3,G[2]);b.rect(79,yy+7,4,1,G[3])
for iy in range(2):
    for ix in range(3):art.sprite('boss%d%d'%(iy,ix),b.crop(ix*32,iy*32,32,32),pal=enemy,region='spr')

# Five low-contrast parallax layers constructed from reusable, tile-aligned motifs.
# No extra opaque backdrop per mission: the existing infinity layer is tinted in code.
M=fleet.metal; L=fleet.light
def motif(fn):
    z=Img(8,8);fn(z);return z
pebble=motif(lambda z:(z.poly([(0,3),(3,0),(7,2),(7,5),(4,7),(1,6)],M[1]),z.line(2,2,5,1,M[2])))
rocklet=motif(lambda z:(z.poly([(1,2),(5,0),(7,3),(6,7),(2,6)],M[0]),z.pset(3,2,M[2])))
cloud=motif(lambda z:(z.rect(0,3,8,3,M[1]),z.line(0,2,7,2,M[0]),z.line(0,6,7,6,M[0])))
cloudend=motif(lambda z:(z.poly([(0,2),(3,2),(7,4),(3,6),(0,6)],M[1]),z.line(1,2,4,3,M[2])))
bubble=motif(lambda z:(z.rect(2,2,4,4,M[1]),z.pset(3,2,L[1]),z.pset(5,5,M[0])))
pipe=motif(lambda z:(z.rect(2,0,4,8,M[1]),z.line(2,0,2,7,M[2]),z.line(5,0,5,7,M[0])))
girder=motif(lambda z:(z.rect(0,0,8,2,M[1]),z.rect(0,6,8,2,M[1]),z.line(0,2,7,5,M[2])))
column=motif(lambda z:(z.rect(1,0,6,8,M[0]),z.line(2,0,2,7,M[2]),z.rect(4,3,2,2,L[0])))
battery=motif(lambda z:(z.rect(0,0,8,8,M[0]),z.rect(1,1,6,6,M[1]),z.rect(2,2,4,2,L[0]),z.line(2,6,5,6,M[2])))
for i,name in enumerate(['belt','storm','water','yard','citadel']):
    scene=Img(256,224)
    def place(tile,x,y):scene.blit(tile,x*8,y*8)
    if name=='belt':
        for n in range(28):
            x=(n*13+3)%32;y=(n*7+5)%25+1
            place(pebble if n%3==0 else rocklet,x,y)
    elif name=='storm':
        for n in range(7):
            x=(n*9+2)%25;y=2+n*4
            for j in range(5):place(cloud,x+j,y)
            place(cloudend,x+5,y)
    elif name=='water':
        for n in range(19):place(bubble,(n*7)%32,(n*5)%24+2)
        for x in (3,13,25):
            for y in range(16,28):place(pipe,x,y)
            for j in range(5):place(girder,x+j,20)
    elif name=='yard':
        for x in (2,11,21,30):
            for y in range(3,26):place(column,x,y)
        for y in (5,24):
            for x in range(32):place(girder,x,y)
    else:
        for x in (2,7,15,22,28):
            for y in range(4,25):place(column,x,y)
            for j in (-1,0,1):place(battery,x+j,8+(x%5))
        for x in range(32):
            place(girder,x,4);place(girder,x,25)
    art.scene(name,scene,pal=fleet,region='spr',at=(128+(i%4)*32,28+(i//4)*28))
# Chunky, slanted metallic title bands: a larger NOVA and smaller SQUADRON.
logo=Img(256,48)
a=big_text('NOVA',title.metal,scale=3,outline=title.edge,shadow=title.shade)
c=big_text('SQUADRON',title.metal,scale=2,outline=title.edge,shadow=title.shade)
logo.blit(a,(256-a.w)//2,0); logo.blit(c,(256-c.w)//2,25)
art.scene('logo',logo,pal=title,at=(96,0))
# Stream scenery into field-only tiles; never overwrite sprites or other maps.
import struct
field=[art.map[y][x] for y in range(28) for x in range(32)]
other={art.map[m['my']+y][m['mx']+x]&1023 for name,m in art.scenes.items() if name!='field' for y in range(m['h']) for x in range(m['w'])}
pool=sorted(({e&1023 for e in field}-{0})-other)
def pack_field(tiles,entries):
    data=bytearray(struct.pack('<H',len(tiles)))
    for index,im in tiles:
        data+=struct.pack('<H',index)
        for row in im.px:
            data+=bytes(row[x]|row[x+1]<<4 for x in range(0,8,2))
    data+=struct.pack('<896H',*entries)
    return data
art.rom['field0']=pack_field([(i,art._tile_at(i)) for i in pool],field)
def vista(stage):
    im=Img(256,224);N=space.nebula;P=space.planet
    if stage!=3:stars(im,space.star,density=.0018,seed=90+stage)
    for y in range(224):
        for x in range(256):
            c=0
            if stage==1: # Rocky moon and distant cratered fragments.
                for cx,cy,r in [(-13,204,112),(225,17,45),(179,89,17)]:
                    dx,dy=x-cx,y-cy;d=math.hypot(dx,dy)
                    edge=r*(1+.045*math.sin(math.atan2(dy,dx)*7)+.06*math.cos(math.atan2(dy,dx)*4))
                    if d<edge:
                        light=(1-d/r)*1.4+(1-dy/r)*.8
                        noise=.6*math.sin(x*.13+y*.09)+.3*math.cos(y*.2-x*.17)
                        c=P[max(0,min(4,int(light+noise)))]
                        for ox,oy,rr in [(-32,-38,19),(34,11,25),(18,-64,12),(-48,35,16)]:
                            dd=math.hypot(dx-ox,dy-oy)
                            if dd<rr:c=P[0 if dd<rr-3 else 3]
            elif stage==2: # Curved storm bands and a giant cyclone.
                dx=x-165;dy=y-263;d=math.hypot(dx,dy)
                if d<170:
                    a=math.atan2(y-150,x-165)
                    swirl=math.sin(math.hypot((x-165)*.62,y-150)*.26+a*2.4)
                    v=math.sin(y*.18+2*math.sin(x*.025))+.7*swirl
                    c=P[max(0,min(4,int(2+v)))]
                    if d>167:c=P[4]
                elif 20<y<65+12*math.sin(x*.034):c=N[max(0,min(2,int((y-20)/22)))]
            elif stage==3: # Submerged industrial moon: shafts and seabed.
                ridge=177+13*math.sin(x*.048)+9*math.cos(x*.079)
                if y>=ridge:c=P[0 if y>ridge+7 else 2]
                elif y<124:
                    shaft=math.sin((x+y*.29)*.075)
                    c=N[0 if shaft<.65 else min(2,max(0,int((115-y)/48)))]
                elif (x*17+y*31)%283==0:c=P[3]
            elif stage==4: # Orbital shipyard open bays and diagonal gantries.
                z=(x+y//2)%88
                if y<51 or y>174:
                    c=P[1 if (x//42+y//24)%2 else 0]
                    if y%24 in (0,1) or (x+y//2)%42 in (0,1):c=P[3]
                    elif 7<z<33 and y%24 in (8,9,10):c=P[2]
                elif z<8:c=P[0] if z>1 else P[2]
            else: # Enormous segmented orbital command ring.
                dx=(x-181)*.77;dy=y-108;d=math.hypot(dx,dy);a=math.atan2(dy,dx)
                if 59<d<94:
                    band=int((a+math.pi)*9)
                    c=P[1+(band%3)] if 63<d<90 else P[4]
                    if band%5==0:c=P[0]
                elif abs(dx)<23 and abs(dy)<49 and abs(dx)+abs(dy)*.4<34:c=P[2 if abs(dx)>17 else 1]
                elif abs(dy)<2 and abs(dx)<64:c=P[3]
            if c:im.pset(x,y,c)
    return im
for stage in range(1,6):
    im=vista(stage)
    # Share duplicate tiles. If a scene exceeds the reserved pool, quantize
    # in 2px blocks, preserving the larger silhouette rather than stealing tiles.
    for block in (1,2,4):
        if block>1:
            for y in range(0,224,block):
                for x in range(0,256,block):
                    c=im.px[y][x]
                    for yy in range(y,y+block):
                        for xx in range(x,x+block):im.px[yy][xx]=c
        seen={};tiles=[];entries=[]
        for y in range(0,224,8):
            for x in range(0,256,8):
                cell=im.crop(x,y,8,8)
                if cell.is_empty():entries.append(0);continue
                k=cell.key()
                if k not in seen:
                    seen[k]=len(tiles);tiles.append(cell)
                entries.append(seen[k]+1)
        if len(tiles)<=len(pool):break
    assert len(tiles)<=len(pool),(stage,len(tiles),len(pool))
    art.rom['field'+str(stage)]=pack_field(list(zip(pool,tiles)),[(pool[i-1]|1024) if i else 0 for i in entries])
    print('Field',stage+1,':',len(tiles),'of',len(pool),'reserved tiles, pixel block',block)
art.write(sys.argv[1])
