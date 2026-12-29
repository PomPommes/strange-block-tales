import json, os
H=os.path.dirname(os.path.abspath(__file__))
def a(i,spot,emo,act="idle",face="camera",tint=None): return dict(id=i,spot=spot,facing=face,emotion=emo,action=act,tint=tint)
def p(i,t,spot,c="#b0413e",s=1.0): return dict(id=i,type=t,spot=spot,color=c,scale=s)
R=[ # narration,set,time,(move,framing,target),actors,props,effect,sfx
("In my town, your shadow does whatever you're too scared to do.","street","sunset",("push_in","wide","leo"),[a("leo","center","neutral","shadow_act")],[],"none","riser"),
("Last night, mine packed a suitcase.","bedroom","night",("push_in","medium","case"),[a("leo","left","shocked","cower","right")],[p("case","suitcase","right")],"speed_lines","sting"),
("Most shadows do small things. My teacher's shadow dances during tests.","classroom","day",("static","wide","set"),[a("ms_oak","center","neutral","shadow_act"),a("leo","front_left","laughing","sit","away")],[],"none","pop"),
("The baker's shadow slaps the mayor every single morning.","shop","day",("pan_right","medium","baker"),[a("baker","left","smug","shadow_act"),a("mayor","right","angry")],[p("cake","cake","center","#f4a6c0")],"none","thud"),
("But a suitcase means one thing. Some part of you wants to leave.","bedroom","night",("static","close","leo"),[a("leo","center","scared")],[p("case","suitcase","right")],"dark_vignette","none"),
("I told my sister Ivy. She went completely quiet.","kitchen","day",("static","medium","ivy"),[a("leo","left","scared","idle","ivy"),a("ivy","right","suspicious","idle","leo")],[p("t","table","center","#8b5a2b")],"none","none"),
("Then she showed me her shadow. It was holding a map.","kitchen","day",("push_in","close","ivy"),[a("ivy","center","sad","shadow_act")],[],"flash","whoosh"),
("So that night we followed them. Two shadows, walking without us.","street","night",("pan_left","wide","set"),[a("leo","left","scared","walk","right"),a("ivy","right","scared","walk","right")],[],"fog","footsteps"),
("They stopped at the old gate, where our mom left six years ago.","forest","night",("pull_out","wide","g"),[a("leo","front_left","sad","idle","away"),a("ivy","front_right","sad","idle","away")],[p("g","gate","center","#444a55",1.2)],"fog","none"),
("I was only four, but I remember her yellow coat, and the sound of the latch.","forest","night",("push_in","medium","mom"),[a("mom","center","sad","walk","away")],[],"dark_vignette","knock"),
("Dad always said she never looked back.","forest","night",("static","close","leo"),[a("leo","center","crying")],[],"none","none"),
("Ivy grabbed my sleeve. Our shadows had put the suitcase down, and they were pointing.","forest","night",("pan_right","medium","set"),[a("leo","left","shocked","shadow_act","right"),a("ivy","right","scared","point","left")],[p("case","suitcase","center")],"none","riser"),
("But there was already a shadow at the gate. A tall one.","forest","night",("push_in","medium","g"),[a("ivy","left","shocked","point","right")],[p("g","gate","center","#444a55",1.2)],"dark_vignette","knock"),
("It had been standing there for six years. Waiting to come home.","forest","night",("orbit","wide","g"),[a("mom","center","sad","shadow_act")],[p("g","gate","back_left","#444a55",1.2)],"fog","bell"),
("Because her shadow had done the thing she was too scared to do. It stayed.","forest","night",("push_in","close","mom"),[a("mom","center","crying","shadow_act")],[],"none","none"),
("Our shadows weren't packing to leave.","forest","sunset",("static","close","ivy"),[a("ivy","center","happy")],[],"sparkle","sparkle"),
("They were packing to bring her back. And this morning, there was a knock at our door.","forest","sunset",("pull_out","wide","set"),[a("leo","left","happy","cheer"),a("mom","center","crying","wave"),a("ivy","right","happy","cheer")],[p("case","suitcase","front_right")],"sparkle","none"),
]
def c(i,role,sc,skin,hair,hc,top,tc,bc,acc="none"): return dict(id=i,role=role,voice="narrator",scale=sc,skin=skin,hair=hair,hair_color=hc,top=top,top_color=tc,bottom_color=bc,accessory=acc)
story=dict(id="2026-12-29-shadow-suitcase",title="My Shadow Packed a Suitcase",description="In this town, your shadow does what you're too scared to do.",tags=["story","animation","shorts"],
 variety=dict(rule_family="shadows",main_setting="forest",stake="missing-parent",twist="helpers-not-threat",ending="reunion",narrator_role="son",tone="bittersweet",structure="follow-the-mystery"),
 music="dreamy",narrator_voice="male",
 cast=[c("leo","narrator",.85,"#ffd0a0","messy","#6b3f1d","hoodie","#9b4ddb","#2b3350"),c("ivy","other",.95,"#ffd0a0","ponytail","#6b3f1d","jacket","#2fa38a","#39405e","scarf"),
  c("mom","other",1.1,"#f5c496","long","#54311a","dress","#d8606b","#5a3b52"),c("ms_oak","other",1.1,"#b9794f","bun","#2a1a12","jacket","#3f6fb5","#333333","glasses"),
  c("baker","other",1.1,"#e8b48a","cap","#ffffff","apron","#f0f0f0","#6d4c41"),c("mayor","other",1.1,"#f1c7a5","bald","#777777","uniform","#22304f","#1a2238","hat")],
 shots=[dict(id=f"s{i+1:02d}",narration=n,set=s,time=t,camera=dict(move=m[0],framing=m[1],target=m[2]),actors=ac,props=pr,effect=e,sfx=x) for i,(n,s,t,m,ac,pr,e,x) in enumerate(R)])
# stand-in timeline at a steady pace, so the engine can be built before the voice exists
t=0; words=[]; shots=[]
for s in story["shots"]:
    st=t; t+=.12
    for w in s["narration"].split():
        d=.13+.042*len(w); words.append(dict(w=w,start=round(t,3),end=round(t+d,3),shot=s["id"])); t+=d+(.22 if w[-1] in ".,?!" else .015)
    t+=.35; shots.append(dict(id=s["id"],start=round(st,3),end=round(t,3)))
for q,n in zip(shots[1:],shots): q["start"]=n["end"]
json.dump(story,open(H+"/story.json","w"),indent=1,ensure_ascii=False)
json.dump(dict(duration=shots[-1]["end"],words=words,shots=shots),open(H+"/timeline.json","w"),indent=1)
print(len(words),"words",len(shots),"shots",shots[-1]["end"],"s")
