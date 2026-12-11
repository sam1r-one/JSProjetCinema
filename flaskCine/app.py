from flask import Flask, jsonify, render_template, request
import pymysql
import pymysql.cursors
from config import Config

app = Flask(__name__)

def get_db_connection():
    return pymysql.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )

# Liste des films pour le menu "Films" : disponible dans tous les templates
@app.context_processor
def menu_films():
    connection = None
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute("SELECT id_film, nom_film FROM film ORDER BY nom_film;")
            films = cursor.fetchall()
        return {"films_menu": films}
    except pymysql.MySQLError:
        return {"films_menu": []}
    finally:
        if connection and connection.open:
            connection.close()

@app.route('/')
def accueil():
    return render_template("index.html")
@app.route('/seances')
def home():
    connection = None
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute("UPDATE seance SET date_heure = CONCAT(CURDATE(), ' ', TIME(date_heure));")
            connection.commit()
            sql = """
                  SELECT seance.id_seance,
                         seance.date_heure,
                         seance.version_langue,
                         film.id_film,
                         film.nom_film,
                         film.affiche,
                         salle.numero_salle
                  FROM seance
                  JOIN film ON seance.id_film = film.id_film
                  JOIN salle ON seance.id_salle = salle.id_salle
                  WHERE seance.date_heure >= NOW()
                  ORDER BY seance.date_heure ASC;
                  """
            cursor.execute(sql)
            seances_liste = cursor.fetchall()

            return render_template("seances.html", seances=seances_liste)

    except pymysql.MySQLError as error:
        return f'Erreur BDD {error}', 500

    finally:
        if connection and connection.open:
            connection.close()

@app.route('/film/<int:id_film>')
def film(id_film):
    connection = None
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = ("SELECT id_film, nom_film, duree, interdit_16, langue, resume, affiche "
                   "FROM film "
                   "WHERE id_film = %s;")
            cursor.execute(sql, (id_film,))
            film = cursor.fetchone()

        print(f"Film récuperer : {film}")
        return render_template("film.html", film=film)

    except pymysql.MySQLError as error:
        return f'Erreur BDD {error}',500
    finally:
        if connection and connection.open:
            connection.close()


@app.route('/getseances/<int:numSalle>')
def getseance(numSalle):
    connection = None
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute("UPDATE seance SET date_heure = CONCAT(CURDATE(), ' ', TIME(date_heure));")
            connection.commit()
            sql = """
                  SELECT film.nom_film, seance.date_heure, seance.version_langue, film.interdit_16
                  FROM seance
                           JOIN film ON seance.id_film = film.id_film
                           JOIN salle ON seance.id_salle = salle.id_salle
                  WHERE salle.numero_salle = %s
                    AND DATE(seance.date_heure) = CURDATE()
                  ORDER BY seance.date_heure ASC;
                  """
            cursor.execute(sql, (numSalle,))
            result = cursor.fetchall()

        liste_seance = []
        for seance in result:
            if seance["interdit_16"] == 1:
                interdiction = "16"
            else:
                interdiction = "0"

            seance_formatee = {
                "horaire": seance["date_heure"].strftime("%Hh%M"),
                "titre": seance["nom_film"],
                "version": seance["version_langue"],
                "interdit_16": interdiction
            }
            liste_seance.append(seance_formatee)

        return jsonify(liste_seance)

    except pymysql.MySQLError as error:
        return f'Erreur BDD {error}',500
    finally:
        if connection and connection.open:
            connection.close()

LANGUES = ["français", "anglais"]

@app.route("/admin/add_film", methods=["GET"])
def add_film_form():
    return render_template("admin/add_film.html")

@app.route("/admin/add_film", methods=["POST"])
def add_film_post():
    titre = request.form.get("titre", "").strip()
    duree_texte = request.form.get("duree", "").strip()
    langue = request.form.get("langue", "").strip().lower()
    interdit_16 = 1 if request.form.get("interdiction_16") is not None else 0
    resume = request.form.get("resume", "").strip()
    affiche = request.form.get("affiche", "").strip()

    try:
        duree = int(duree_texte)
    except ValueError:
        duree = None

    if (
        not titre
        or len(titre) > 255
        or not resume
        or len(resume) >= 600
        or not affiche
        or langue not in LANGUES
        or duree is None
        or not (1 <= duree <= 600)
    ):
        return render_template(
            "admin/add_film.html",
            message="Le formulaire contient des erreurs, merci de vérifier vos information",
            succes=False,
        )

    connection = None
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = """
                INSERT INTO film (nom_film, duree, interdit_16, langue, resume, affiche)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (titre, duree, interdit_16, langue, resume, affiche))
            nb = cursor.rowcount
        connection.commit()

        if nb > 0:
            return render_template(
                "admin/add_film.html",
                message=f"le film {titre} a bien été ajouté",
                succes=True,
            )

        return render_template(
            "admin/add_film.html",
            message="il y a eu un pb, merci de réesssayer",
            succes=False,
        )

    except pymysql.MySQLError as err:
        if connection and connection.open:
            connection.rollback()
        print("Erreur BDD :", err)
        return render_template(
            "admin/add_film.html",
            message="il y a eu un pb, merci de réesssayer",
            succes=False,
        )
    finally:
        if connection and connection.open:
            connection.close()

if __name__ == '__main__':
    app.run(debug=True)
