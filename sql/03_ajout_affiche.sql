-- Ajout de l'affiche de chaque film (nom du fichier dans flaskCine/static/images)
ALTER TABLE film ADD COLUMN affiche VARCHAR(255) NULL;

UPDATE film SET affiche = 'affiche-leemiller.png'     WHERE nom_film = 'Lee Miller';
UPDATE film SET affiche = 'affiche-croquette.jpg'     WHERE nom_film = 'Croquette';
UPDATE film SET affiche = 'affiche-smile.jpg'         WHERE nom_film = 'Smile 2';
UPDATE film SET affiche = 'affiche-azur-et-asmar.jpg' WHERE nom_film = 'Azur et Asmar';

-- Séance pour Azur et Asmar en salle 7
INSERT INTO seance (date_heure, version_langue, id_film, id_salle)
VALUES (CONCAT(CURDATE(), ' 20:30:00'), 'VF',
        (SELECT id_film FROM film WHERE nom_film = 'Azur et Asmar'),
        (SELECT id_salle FROM salle WHERE numero_salle = 7));
