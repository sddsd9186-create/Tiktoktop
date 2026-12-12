TIKTOK TOP 3 — Windows 11

1) Installe Python 3.10 ou plus récent depuis python.org.
   Pendant l'installation, coche "Add Python to PATH".

2) Ouvre le dossier et double-clique sur INSTALLER.bat.
3) Quand l'installation est terminée, double-clique sur LANCER.bat.
4) Entre le pseudo du créateur du LIVE (sans @), puis clique CONNECTER AU LIVE.
5) Clique OUVRIR OVERLAY. La petite fenêtre est indépendante et reste au-dessus des autres fenêtres.

Commandes :
- TIMER : démarre / relance le compte à rebours avec la durée indiquée.
- FREEZE : met le compte à rebours en pause / le reprend.
- LOCK : empêche les nouveaux cadeaux de modifier le classement.
- RESET CLASSEMENT : remet les scores à zéro.

IMPORTANT :
- Le programme se connecte à un LIVE public via son pseudo. Il ne demande pas le mot de passe TikTok.
- La lecture des événements TikTok LIVE utilise TikTokLive, une bibliothèque communautaire non officielle. TikTok peut modifier son protocole et la connexion peut cesser de fonctionner.
- Selon les événements accessibles, TikTokLive peut exposer une valeur de cadeau en diamants plutôt qu'en pièces achetées. Le programme utilise le champ de valeur disponible et affiche une astérisque : vérifie les totaux avec un LIVE de test avant de t'en servir en direct.
- L'avatar est représenté par l'initiale dans cette première version.
- Cette version est un prototype : elle ne contrôle pas le jeu/stream lui-même. FREEZE concerne le compte à rebours et LOCK concerne le classement.

Pour installer manuellement :
    py -m pip install -r requirements.txt
Pour lancer :
    py app.py


CREER UN FICHIER .EXE :
Sur Windows 11, installe Python si necessaire, puis double-clique sur CREER_EXE.bat.
Le fichier dist\TikTokTop3.exe sera cree a la fin.
