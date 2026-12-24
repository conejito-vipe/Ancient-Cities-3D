#!/usr/bin/env python3
"""Troja: Messwerte aus den gemeinfreien Tafeln von Dörpfeld 1902 in Projektkoordinaten umrechnen.

Eingabe: von Hand abgegriffene Punkte (unten im Skript), keine Bilddateien im Repo.
  Q01 Dörpfeld, Troja und Ilion (1902), Tafel V, VII (1:800, 20-m-Quadrate), Tafel II, Fig. 470
      Scans: https://archive.org/details/trojaundilionerg02dorp (Bilder 0269 bis 0283, 0224)
  Q05 Kayan u. a. 2021, Fig. 3 (20-m-Quadrate der Troia-Grabung): Verteidigungsgraben
Ausgabe: gebaeude_umrisse.csv, burgmauer.csv, graben_unterstadt.csv, stadtmauer_ilion.csv

Plankoordinaten: X = Meter östlich der Westkante von Quadrat A, Y = Meter südlich;
Quadrat (Buchstabe n, Zahl r) reicht von X = 20(n-1) bis 20n und Y = 20r bis 20(r+1).
Die Tafeln wurden an ihrem 20-m-Netz entzerrt (mittlerer Restfehler der Netzlinien 0,03 m).
Umrechnung in Projektmeter (Nullpunkt 39.9575 N, 26.2389 O): Drehung 4,76 Grad gegen den Uhrzeigersinn
(Plan nach magnetisch Nord), Maßstab 1, Verschiebung über OpenStreetMap-Umrisse von Turm VI h, Turm VI g,
Haus VI F und Rampe FM (Restfehler 0,5 bis 3 m; OSM-Umriss von VI M weicht 7 bis 8 m ab und zählt nicht).
"""
import csv, math, os
HIER = os.path.dirname(os.path.abspath(__file__))
TH, TX, TY = math.radians(4.76), -141.9, 112.26

def lokal(X, Y):
    c, s = math.cos(TH), math.sin(TH)
    return c * X + s * Y + TX, s * X - c * Y + TY

def wgs(x, y):
    return 39.9575 + y / 111035, 26.2389 + x / (111320 * math.cos(math.radians(39.9575)))

GEB = {  # id: (Name, Tafel, Teil, Punkte in Plankoordinaten)
 'T10': [('Außenkante', [(10.2,125.2),(21.2,120.7),(28.2,138.7),(26.2,139.3),(24.6,133.4),(16.2,136.7),(18.2,142),(17,142.5)]),
         ('Saal innen', [(12.2,126.2),(20.5,123),(24.5,133.3),(16.2,136.7)])],
 'T11': [('Fundament Nordwand', [(7.5,106.7),(26.5,91.7),(27.8,92.7),(9,108.2)]),
         ('Fundament Südwand', [(16.5,117.2),(36.3,101.3),(38.2,102.5),(17.7,119)]),
         ('Querwand', [(14.2,103.8),(15.7,102.7),(22.7,111.8),(21.2,113)])],
 'T12': [('Außenkante r, s, t', [(37,157),(61,167.5),(67.2,153),(59.5,149.5),(56.5,157),(41,149.9)]),
         ('Raum r', [(41.2,151.2),(48.2,154.2),(46.2,159),(39,155.7)]),
         ('Raum s', [(49,154.5),(56,157.5),(53.7,162.5),(47,159.5)]),
         ('Raum t', [(60,150.7),(65,153),(60.2,165.2),(55.2,163.2)])],
 'T13': [('Außenkante', [(146.7,108.7),(164.2,117),(159.7,126.5),(142.7,117.8)])],
 'T14': [('Außenkante', [(164.9,116.3),(174,120.3),(168.5,131.7),(159.7,127.4)]),
         ('Saal innen', [(165.7,118.2),(171.1,120.5),(166.6,129.5),(161.4,126.5)])],
 'T15': [('Außenkante', [(159.7,128.1),(170.2,133.8),(162.3,147.3),(151.9,140.7)])],
 'T16': [('Außenkante ergänzt', [(158.9,146.3),(165.4,151.4),(152.9,168.2),(146.8,163.6)])],
 'T17': [('erhaltener Teil', [(164.2,92),(173.2,106.3),(165.4,110),(157.1,96.5)])],
 'T18': [('Mauerzug', [(165.6,87.3),(161.9,92.5)])],
 'T06': [('Außenkante oben', [(170.4,153.9),(183.9,157.5),(178.6,167.9),(167.5,160.7)])],
 'T07': [('Außenkante', [(120.4,190.7),(132.5,188.6),(135,201.9),(124.8,203.7)])],
 'T05': [('Außenkante', [(179.4,77.1),(187.5,72.1),(192.5,80.6),(194.9,88.5),(191.8,90.1),(191.5,93.2),(189.4,93.9),(188.9,90.1),(184.4,78),(180.4,79.5)]),
         ('Brunnenschacht Bb', [(179.7,82.3),(183,80.9),(185.1,84.7),(181.6,86.1)])],
 'T40': [('Fundament', [(122.6,76.3),(157.8,79.8),(155.9,96),(120.9,92.6)])],
 'T41': [('Außenkante Bezirk', [(104.2,60.8),(207.2,78.3),(191.3,170.4),(84.4,145.8)])],
 'T42': [('Fundament', [(128.3,146.4),(136.9,148.7),(134.8,161.2),(124.7,159.1)])],
 'T45': [('Außenwand', [(146.7,168.2),(173.7,175.1),(168.1,200.3),(139.8,193.5)])],
 'T46': [('Halbrund: West, Scheitel, Ost', [(77.1,202.6),(96.2,183.5),(118.4,210.3)]),
         ('Orchestra: West, Scheitel, Ost', [(91.1,204.8),(97.3,197.8),(103.1,206.5)])],
 'T47': [('Fundament IX A', [(21.9,100.7),(46.8,123.1),(32.4,140.1),(6.5,118)])],
 'T48': [('Fundament IX B', [(81.9,149.7),(117.8,158),(115.8,166.5),(80.2,158.4)])],
}
MAUER = [  # Abschnitt, Kante, Status, Punkte
 ('West','außen','erhalten',[(3.2,117.2),(4.7,122.5),(9,131.5),(15,145),(18.2,149.5)]),
 ('West','innen','erhalten',[(5,117),(9,125),(16.7,141.5),(20.5,148.2)]),
 ('Süd','außen','erhalten',[(17.2,157.5),(24.5,163),(32,166.5),(38,170),(60,180.4),(74.3,185.4),(83.6,189.6),(98.6,192.9),(115.7,196.1),(116.4,198.9),(124.3,197.1)]),
 ('Süd','innen','erhalten',[(21.2,155),(30.5,160.7),(38.5,164),(46.5,169.5),(60,175.4),(74.3,181),(85,185.7),(100,188.9),(110,191.4),(120.4,190.7)]),
 ('Ost, Tor VI T bis VI S','außen','erhalten',[(137.5,193.2),(141.8,191.8),(153.6,187.5),(159.6,181.4),(164.3,172.9),(169.6,163.6),(176,153.6),(182,142.8),(184.4,132.9),(186.3,122.7)]),
 ('Ost, Tor VI T bis VI S','innen','erhalten',[(135.7,188.6),(148.2,183.9),(157.9,175.7),(167.1,161.4),(171.4,152.1),(174.9,145.2),(179.9,133.8),(181.6,121.5)]),
 ('Ost, Tor VI S bis Turm VI g','außen','erhalten',[(188.7,128.6),(192.5,129.8),(194.1,123.4),(188.9,110.1),(187.5,103),(186.3,93.7)]),
 ('Ost, Tor VI S bis Turm VI g','innen','erhalten',[(189.9,120),(186.8,116.7),(184.4,109.6),(182.5,99.2),(181.3,92.3)]),
]
# Nordseite: Ergänzung Dörpfelds, Fig. 470 (Bildpunkte bei 1433 px Breite), an vier Festpunkten eingepasst
F470 = [(740,905),(735,870),(748,835),(780,797),(808,770),(845,760),(880,757),(930,765),(985,785),(1040,812)]
FEST = [((1062,818),(187.5,72.1)),((960,1035),(129.8,196)),((762,965),(18.5,152)),((1048,968),(176,160))]
# Graben: Bildpunkte aus Kayan 2021, Fig. 3 (gedreht, 2000 px Breite); Netz: A-West = 810 px, 1,685 px/m; Y 50 = 492 px, 1,669 px/m
INNEN = [(470,815),(465,870),(445,915),(420,965),(398,1010),(370,1065),(330,1120),(297,1170),(278,1210),(275,1240),(290,1255),(315,1285),(345,1322),(395,1350),(440,1367),(480,1379),(510,1381),(545,1363),(575,1340),(598,1331),(625,1336),(670,1358),(720,1380),(750,1390),(790,1402),(825,1403),(845,1394),(900,1396),(950,1388),(990,1372),(1020,1350),(1050,1315),(1085,1275),(1115,1235)]
AUSSEN = [(200,1215),(165,1290),(180,1340),(210,1375),(250,1425),(290,1465),(350,1480),(475,1515),(570,1560)]
TORE = [('Tor y28/29, Unterbrechung rund 10 m, Palisadenlücke 5 m',(750,1390)),('Unterbrechung n28, nur Magnetik',(388,1348)),('Durchgang H-I 25-26, 5 m',(1085,1275))]
# Stadtmauer Ilion: Bildpunkte aus Tafel II (2000 px Breite), Tafel an 54 Höhenpunkten gegen Copernicus GLO-30 eingepasst
T2 = (0.8374, math.radians(2.55), 10.8, -62.2)   # m/px, Drehung, Lage des Bildpunkts (812, 574)
ILION = [(905,460),(985,447),(1040,437),(1085,405),(1095,320),(1188,262),(1385,290),(1400,383),(1525,427),(1537,545),(1610,552),(1660,610),(1640,700),(1612,790),(1590,880),(1565,960),(1530,1100),(1495,1157),(1350,1165),(1148,1247),(1030,1235),(800,1200),(612,1168),(370,1125),(298,1060),(430,890),(555,735),(597,690),(600,620),(570,500),(580,465),(650,437)]

def kayan(p): return (p[0]-810)/1.685, 50+(p[1]-492)/1.669
def t2(p):
    s,r,x0,y0 = T2; dx,dy=(p[0]-812)*s,-(p[1]-574)*s
    return x0+math.cos(r)*dx-math.sin(r)*dy, y0+math.sin(r)*dx+math.cos(r)*dy
def fig470():
    z=[complex(*a) for a,_ in FEST]; w=[complex(*b) for _,b in FEST]
    a,b=sum(z)/4,sum(w)/4
    k=sum((q-b)*(p-a).conjugate() for p,q in zip(z,w))/sum(abs(p-a)**2 for p in z)
    return [((v:=k*(complex(*p)-a)+b).real, v.imag) for p in F470], [abs(k*(p-a)+b-q) for p,q in zip(z,w)]
def schreibe(name, kopf, zeilen):
    with open(os.path.join(HIER,name),'w',newline='',encoding='utf-8') as f:
        c=csv.writer(f,lineterminator='\n'); c.writerow(kopf); c.writerows(zeilen)
def punkt(x,y): la,lo=wgs(x,y); return [f'{x:.1f}',f'{y:.1f}',f'{la:.6f}',f'{lo:.6f}']

def main():
    K=['x_m','y_m','lat','lon']
    schreibe('gebaeude_umrisse.csv',['id','teil','nr','plan_x_m','plan_y_m']+K+['quelle','konfidenz'],
        [[i,t,n+1,X,Y]+punkt(*lokal(X,Y))+['Q01 Tafel VII' if i>='T40' else 'Q01 Tafel V','A'] for i,L in GEB.items() for t,P in L for n,(X,Y) in enumerate(P)])
    z=[[a,k,s,n+1,X,Y]+punkt(*lokal(X,Y))+['Q01 Tafel V','A'] for a,k,s,P in MAUER for n,(X,Y) in enumerate(P)]
    N,rest=fig470()
    z+=[['Nordwest und Nord','Mitte','ergänzt',n+1,f'{X:.1f}',f'{Y:.1f}']+punkt(*lokal(X,Y))+['Q01 Fig. 470','D'] for n,(X,Y) in enumerate(N)]
    schreibe('burgmauer.csv',['abschnitt','kante','status','nr','plan_x_m','plan_y_m']+K+['quelle','konfidenz'],z)
    z=[]
    for name,P,ko in (('innerer Graben',INNEN,'A'),('äußerer Graben',AUSSEN,'B')):
        z+=[[name,n+1]+punkt(*lokal(*kayan(p)))+['Q05 Fig. 3',ko] for n,p in enumerate(P)]
    z+=[[n,1]+punkt(*lokal(*kayan(p)))+['Q05 Fig. 3; Q03 S. 616 bis 618; Q04','A'] for n,p in TORE]
    schreibe('graben_unterstadt.csv',['element','nr']+K+['quelle','konfidenz'],z)
    schreibe('stadtmauer_ilion.csv',['nr']+K+['quelle','konfidenz'],[[n+1]+punkt(*t2(p))+['Q01 Tafel II','C'] for n,p in enumerate(ILION)])
    # Kontrollwerte
    L=lambda P:sum(math.dist(a,b) for a,b in zip(P,P[1:]))
    A=lambda P:abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1])))/2
    ring=MAUER[0][3]+MAUER[2][3]+MAUER[4][3]+MAUER[6][3]+[(187.5,72.1)]+N[::-1]
    print('Burgmauer außen: Umfang %.0f m, Fläche %.2f ha; Restfehler Fig. 470: %s'%(L(ring+ring[:1]),A(ring)/1e4,[round(r,1) for r in rest]))
    i=[lokal(*kayan(p)) for p in INNEN]; print('innerer Graben %.0f m'%L(i),'äußerer %.0f m'%L([lokal(*kayan(p)) for p in AUSSEN]))
    s=[t2(p) for p in ILION]; print('Stadtmauer Ilion %.0f m, %.1f ha'%(L(s+s[:1]),A(s)/1e4))
    a=i+[lokal(187,120),lokal(187,72)]+[lokal(*p) for p in N[::-1]]; print('Fläche Graben mit Burg, Ostseite gerade geschlossen: %.1f ha'%(A(a)/1e4))
if __name__=='__main__': main()
