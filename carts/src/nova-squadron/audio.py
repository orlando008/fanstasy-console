# Nova Squadron's audio: carts/src/nova-squadron/audio.json.
#   python3 carts/src/nova-squadron/audio.py carts/src/nova-squadron/audio.json
# Eight original cues (title, 3 stage pairs, 2 boss cues, victory, defeat), and effects in code.js. Written with the song
# toolkit (tools/devkit/music/kit.py; its header explains the bar() arguments). Rules (playbook section 5):
# leads are quiet, with no vibrato; songs use channels 0 to 5 and effects 6 and 7 (code.js takes turns); the drums are
# samples on channel 5. The new sound chip (SPEC 5): sampled instruments from samples.py (a.voice) and an echo per song.
# After a change: node tools/devkit/music/loud.mjs carts/nova-squadron.nova --check (levels; the lead alone must stay at most
# 0.07 RMS and 0.75 of the mix) and python3 tools/devkit/music/clash.py on the json.
# Ready-made songs (a boss theme, a victory, a town...): tools/devkit/music/songs/README.md, added after the game's own
# with library.add(a, name), which returns the song's number.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../tools/devkit/music'))
from kit import *

a = Audio(chip=2)
a.sample(kick()); a.sample(snare()); a.sample(hat(0.05, 70, 3)); a.sample(hat(0.15, 22, 5))

a.voice('LEAD', 'flute', 5, -0.15)
a.voice('BASS', 'bass', 12)
a.instrument('HAT', 'sample', 0, 0, 15, 0, 4, pan=0.25, sample=2)
a.instrument('OHAT', 'sample', 0, 0, 15, 0, 4, pan=0.25, sample=3)
a.voice('PAD', 'strings', 5, 0.2)
a.voice('ARP', 'pluck', 13, 0.25)
a.instrument('KICK', 'sample', 0, 0, 15, 0, 12, sample=0, echo=2)
a.instrument('SNARE', 'sample', 0, 0, 15, 0, 10, sample=1, echo=5)
a.voice('SOFTHORN', 'brass', 6, -0.15, a=6)
a.instrument('BLIP', 'pulse12', 0, 3, 0, 0, 8)                 # effects from here on
a.instrument('CHIME', 'pulse50', 0, 6, 5, 6, 9)
a.instrument('THUD', 'pulse50', 0, 4, 0, 0, 11)
a.instrument('CRUNCH', 'noise', 0, 8, 3, 6, 9)
a.instrument('FANFARE', 'pulse25', 0, 6, 11, 6, 9)

# Eight original orchestral/chip cues, written from a common short-long-short military motif.
# The arrangements are composed for the cartridge: chord-tone melodies, brass, low strings,
# bass ostinatos, drum cadences; no external compositions or recordings.
def pitch_name(n):
    return NAMES[n%12].replace('-','')+str(n//12)
def motif(key,ch,shape):
    tones=key.chord(ch)
    out=[]
    for token in shape.split():
        if token in ('-','.'):out.append(token);continue
        i=int(token[0]);v=tones[i]%12
        choices=[v+36,v+48,v+60]
        pitch=min(choices,key=lambda n:abs(n-54))
        if token.endswith('+') and pitch<60:pitch+=12
        out.append(pitch_name(pitch))
    return ' '.join(out)
def compose(root,scale,speed,chords,style,one_shot=False):
    key=Key(root,scale);s=a.song(key,speed,echo=(5,4,4,8))
    variants={
      'title':['0 - 2 - 1 - 2 .','0 . 0 - 2 - 1 .','2 - 1 - 0 - 2 .','0 - - - 2 - 0 .'],
      'march':['0 . 0 2 1 - 2 .','2 . 1 0 2 - 1 .','0 - 2 . 0 1 2 .','2 1 0 . 2 - 0 .'],
      'deep':['0 - - 2 1 - - .','2 - 1 - 0 - 2 .','1 - 2 - 0 - 1 .','0 - 2 - 1 - 0 .'],
      'assault':['0 . 2 0 1 . 2 .','2 . 0 2 1 - 0 .','1 . 2 1 0 . 2 .','2 - 1 0 2 - 0 .'],
      'boss':['0 . 0 . 2 1 0 .','2 . 2 . 1 0 2 .','0 2 0 . 1 2 0 .','2 1 0 . 2 1 0 .'],
      'victory':['0 - 1 - 2 - - .','1 - 2 - 0 - - .','2 - 1 - 2 - 0 .','0 - - - 2 - 0 .'],
      'defeat':['2 - 1 - 0 - - .','1 - 0 - 2 - - .','2 - 1 - 0 - - .','0 - - - . . . .']
    }[style]
    for i,ch in enumerate(chords):
        section=i//4
        # First four bars present the ostinato/pad at normal level before the lead enters.
        lead=None if i<4 and not one_shot else motif(key,ch,variants[(i+section)%4])
        intense=style in ('assault','boss')
        drums=('soft' if style in ('title','deep','defeat') else 'drive' if intense else 'basic')
        bass='1 - - - 5 - - -' if style in ('title','deep','defeat') else '1 . 1 5 1 . 5 .'
        upper='pad' if section%2==0 or style in ('title','defeat','victory') else 'arp'
        s.bar(16,ch,lead,li='SOFTHORN' if style!='deep' or section%2==0 else 'LEAD',lv=12,
              drums=drums,bass=bass,upper=upper,fill=intense and i%4==3)
    s.finish(loop=None if one_shot else 0)

# 0: title / briefing - "A Fleet at Dawn"
compose('A',MINOR,7,['1','6','3','7','1','4','6','5+','1','6','3','7'],'title')
# 1: missions 1 and 2 - "Break the Line"
compose('E',MINOR,6,['1','7','6','7','1','3','6','5+','1','4','6','7','1','7','6','5+'],'march')
# 2: missions 3 and 4 - "Under the Storm"
compose('D',MINOR,7,['1','4','6','7','1','6','4','5+','1','3','7','4','6','7','5+','1'],'deep')
# 3: missions 5 and 6 - "Last Offensive"
compose('A',MINOR,5,['1','6','7','1','1','4','6','5+','1','3','7','6','4','6','5+','1'],'assault')
# 4: capital ship duel - "Heavy Batteries"
compose('D',MINOR,5,['1','1','6','7','1','5+','4','5+','1','6','7','5+'],'boss')
# 5: final flagship - "Meridian's Fall"
compose('E',MINOR,5,['1','6','4','5+','1','7','6','7','1','4','6','5+','1','6','5+','1'],'boss')
# 6: mission clear / victory - "Homeward Signal"
compose('C',MAJOR,7,['1','4','5','1'],'victory',True)
# 7: defeat / continue - "Lost Squadron"
compose('A',MINOR,9,['1','6','4','1'],'defeat',True)

# --- Effects: the order is the SFX table in code.js ---
a.effect(1, ['E-6', 'OFF'], 'BLIP')                                # 0 menu move
a.effect(2, ['C-6', 'G-6', 'OFF'], 'CHIME')                        # 1 select
a.effect(2, ['E-5', 'B-5', 'OFF'], 'CHIME')                        # 2 pause
a.effect(3, ['C-4', 'G-3', 'D-3', 'A-2', 'OFF'], 'CRUNCH')         # 3 a hit (noise)
a.effect(6, ['G-4', 'E-4', 'C-4', None, 'D-4', None, 'C-4', 'OFF'], 'FANFARE')   # 4 game over
a.effect(1, ['C-6', 'G-6', 'OFF'], 'BLIP')                         # 5 a point
a.effect(4, ['C-5', 'E-5', 'G-5', 'C-6', None, 'G-5', 'C-6', 'OFF'], 'FANFARE')  # 6 a record

a.effect(1, ['D-4', 'A-3', 'OFF'], 'THUD') # 7 autocannon
a.effect(2, ['C-3', 'G-2', 'OFF'], 'CRUNCH') # 8 enemy explosion
a.effect(2, ['G-5','C-6','OFF'], 'CHIME') # 9 energy collection
a.effect(3, ['C-5','E-5','G-5','C-6','OFF'], 'FANFARE') # 10 module purchase
a.effect(2, ['A-3','G-3','D-3','OFF'], 'THUD') # 11 rocket / missile launch
a.effect(2, ['G-4','E-4','OFF'], 'BLIP') # 12 pulse beam
a.effect(2, ['G-5','D-5','OFF'], 'CHIME') # 13 shield
a.effect(3, ['C-5','G-5','C-6','OFF'], 'FANFARE') # 14 checkpoint
a.effect(3, ['A-4','OFF','A-4','OFF'], 'BLIP') # 15 attack warning
a.effect(2, ['C-4','G-4','C-5','OFF'], 'CHIME') # 16 deploy
a.effect(4, ['C-5','E-5','G-5','C-6','OFF'], 'FANFARE') # 17 mission clear
a.effect(3, ['E-4','A-4','E-5','OFF'], 'CHIME') # 18 continue
a.effect(2, ['G-4','E-3','C-3','OFF'], 'CRUNCH') # 19 lightning discharge
a.effect(2, ['D-3','A-2','OFF'], 'THUD') # 20 gate machinery
a.write(sys.argv[1], songs=8)
