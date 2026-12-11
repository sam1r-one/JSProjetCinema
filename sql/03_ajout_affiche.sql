-- Ajout de l'affiche de chaque film (nom du fichier dans flaskCine/static/images)
ALTER TABLE film ADD COLUMN affiche VARCHAR(255) NULL;

UPDATE film SET affiche = 'affiche-leemiller.png'     WHERE id_film = 1;
UPDATE film SET affiche = 'affiche-croquette.jpg'     WHERE id_film = 2;
UPDATE film SET affiche = 'affiche-smile.jpg'         WHERE id_film = 3;
UPDATE film SET affiche = 'affiche-azur-et-asmar.jpg' WHERE id_film = 4;

-- Séance pour Azur et Asmar en salle 7
INSERT INTO seance (date_heure, version_langue, id_film, id_salle)
VALUES (CONCAT(CURDATE(), ' 20:30:00'), 'VF', 4, 7);
