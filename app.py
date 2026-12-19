import sqlite3
from flask import Flask, render_template, request, abort, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "my_bookstore_secret_key_change_me"


def get_db_connection():
    conn = sqlite3.connect("books_v8.db")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titre TEXT NOT NULL,
            auteur TEXT NOT NULL,
            prix TEXT NOT NULL,
            category TEXT NOT NULL,
            language TEXT NOT NULL,
            image TEXT NOT NULL,
            description TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    count = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
    if count == 0:
        sample_books = [
            # --- ENGLISH (22 books) ---
            (
                "Twisted Love",
                "Ana Huang",
                "14 €",
                "Romance",
                "English",
                "https://covers.openlibrary.org/b/isbn/9781728274867-L.jpg?default=false",
                "Alex Volkov is a devil blessed with the face of an angel and cursed with a past he can't escape. When he is forced to look after his best friend's sister, Ava Chen, sparks fly and dangerous secrets begin to unravel.",
            ),
            (
                "Twisted Games",
                "Ana Huang",
                "14 €",
                "Romance",
                "English",
                "https://covers.openlibrary.org/b/isbn/9781728274874-L.jpg?default=false",
                "Rhys Larsen is a strict, rule-following bodyguard. Princess Bridget von Ascheberg is the one person he is paid to protect, and the one he must not want. Twisted Games is the second book in Ana Huang's Twisted series and can be read as a standalone.",
            ),
            (
                "Twisted Hate",
                "Ana Huang",
                "14 €",
                "Romance",
                "English",
                "https://covers.openlibrary.org/b/isbn/9781728274881-L.jpg?default=false",
                "Josh Chen and Jules Ambrose have hated each other since the moment they met. When they decide to call a truce with an enemies-with-benefits arrangement, they quickly realize the line between hate and love is dangerously thin.",
            ),
            (
                "Twisted Lies",
                "Ana Huang",
                "15 €",
                "Romance",
                "English",
                "https://covers.openlibrary.org/b/isbn/9781728274898-L.jpg?default=false",
                "Charming, deadly, and smart enough to hide it, Christian Harper is a monster dressed in the perfectly tailored suits of a gentleman. When his obsessive desires collide with sweet, guarded Stella Alonso, their fake relationship turns dangerously real.",
            ),
            (
                "King of Wrath",
                "Ana Huang",
                "15 €",
                "New Arrivals",
                "English",
                "https://covers.openlibrary.org/b/isbn/9781728289724-L.jpg?default=false",
                "Ruthless CEO Dante Russo never planned to marry—until blackmail forces him into an engagement with Vivian Lau, the daughter of his newest enemy. A captivating arranged-marriage romance full of tension and ambition.",
            ),
            (
                "King of Pride",
                "Ana Huang",
                "15 €",
                "New Arrivals",
                "English",
                "https://covers.openlibrary.org/b/isbn/9781728289731-L.jpg?default=false",
                "Reserved billionaire Kai Young is nothing like the bold, impulsive bartender Isabella Valencia. Yet their forbidden attraction threatens everything Kai has worked to build in this emotional opposites-attract romance.",
            ),
            (
                "Once Upon a Broken Heart",
                "Stephanie Garber",
                "16 €",
                "Romance",
                "English",
                "https://covers.openlibrary.org/b/isbn/9781250268396-L.jpg?default=false",
                "Evangeline Fox believes in true love and happy endings until she learns the love of her life is about to marry another. To stop the wedding, she strikes a dangerous bargain with the charismatic and wicked Prince of Hearts.",
            ),
            (
                "It Ends with Us",
                "Colleen Hoover",
                "14 €",
                "Romance",
                "English",
                "https://covers.openlibrary.org/b/isbn/9781501110368-L.jpg?default=false",
                "Lily hasn't always had it easy, but that's never stopped her from working hard for the life she wants. A deeply moving story about love, resilience, and the heartbreaking choices that define our future.",
            ),
            (
                "Ugly Love",
                "Colleen Hoover",
                "13 €",
                "Romance",
                "English",
                "https://covers.openlibrary.org/b/isbn/9781476753188-L.jpg?default=false",
                "When Tate Collins meets airline pilot Miles Archer, she knows it isn't love at first sight. Their arrangement has only two rules: never ask about the past, and don't expect a future.",
            ),
            (
                "Pride and Prejudice",
                "Jane Austen",
                "10 €",
                "Romance",
                "English",
                "https://covers.openlibrary.org/b/isbn/9780141439518-L.jpg?default=false",
                "Jane Austen's beloved classic follows the spirited Elizabeth Bennet and the proud Mr. Darcy as they navigate misunderstandings, social expectations, and unexpected romance in Regency England.",
            ),
            (
                "The Housemaid",
                "Freida McFadden",
                "14 €",
                "Books",
                "English",
                "https://covers.openlibrary.org/b/isbn/9781538742570-L.jpg?default=false",
                "Every day I clean the Winchesters' beautiful house from top to bottom. I collect their daughter from school. And I cook a delicious meal for the whole family before heading up to eat alone in my tiny room on the top floor.",
            ),
            (
                "1984",
                "George Orwell",
                "11 €",
                "Books",
                "English",
                "https://covers.openlibrary.org/b/isbn/9780451524935-L.jpg?default=false",
                "In a dystopian future ruled by the omnipresent Big Brother, Winston Smith secretly rebels against totalitarian surveillance, censorship, and the manipulation of truth.",
            ),
            (
                "Atomic Habits",
                "James Clear",
                "18 €",
                "New Arrivals",
                "English",
                "https://covers.openlibrary.org/b/isbn/9780735211292-L.jpg?default=false",
                "A practical, science-backed guide showing how tiny, consistent changes in daily habits can compound into remarkable personal and professional results over time.",
            ),
            (
                "The Let Them Theory",
                "Mel Robbins",
                "19 €",
                "New Arrivals",
                "English",
                "https://covers.openlibrary.org/b/isbn/9781401971366-L.jpg?default=false",
                "Mel Robbins introduces a simple yet life-changing mindset tool: stop wasting energy trying to control what others do, let them be themselves, and reclaim your peace and focus.",
            ),
            (
                "The Psychology of Money",
                "Morgan Housel",
                "17 €",
                "New Arrivals",
                "English",
                "https://covers.openlibrary.org/b/isbn/9780857197689-L.jpg?default=false",
                "Through nineteen engaging short stories, Morgan Housel explores the strange ways people think about money and teaches you how to make better sense of one of life's most important topics.",
            ),
            (
                "One Piece, Vol. 1",
                "Eiichiro Oda",
                "7 €",
                "Comics & Manga",
                "English",
                "https://covers.openlibrary.org/b/isbn/9781569319017-L.jpg?default=false",
                "Monkey D. Luffy refuses to let anyone or anything stand in the way of his quest to become the King of the Pirates. His epic journey across the Grand Line begins here!",
            ),
            (
                "Naruto, Vol. 1",
                "Masashi Kishimoto",
                "7 €",
                "Comics & Manga",
                "English",
                "https://covers.openlibrary.org/b/isbn/9781569319000-L.jpg?default=false",
                "Twelve years ago, the Nine-Tailed Fox attacked the Hidden Leaf Village. Now, mischievous young ninja Naruto Uzumaki dreams of earning respect and becoming the village's greatest Hokage.",
            ),
            (
                "Harry Potter and the Philosopher's Stone",
                "J.K. Rowling",
                "12 €",
                "Kids & Teens",
                "English",
                "https://covers.openlibrary.org/b/isbn/9780747532743-L.jpg?default=false",
                "On his eleventh birthday, Harry Potter discovers he is a wizard and is whisked away to Hogwarts School of Witchcraft and Wizardry, where magic, friendship, and mystery await.",
            ),
            (
                "The Great Gatsby",
                "F. Scott Fitzgerald",
                "9 €",
                "Offers",
                "English",
                "https://covers.openlibrary.org/b/isbn/9780743273565-L.jpg?default=false",
                "Set in the glamorous Jazz Age of 1920s Long Island, this classic novel tells the story of mysterious millionaire Jay Gatsby and his obsessive pursuit of the American Dream.",
            ),
            (
                "The Alchemist",
                "Paulo Coelho",
                "11 €",
                "Offers",
                "English",
                "https://covers.openlibrary.org/b/isbn/9780062315007-L.jpg?default=false",
                "Santiago, a young Andalusian shepherd, travels from Spain to the Egyptian desert in search of a hidden treasure—discovering along the way the true meaning of following one's destiny.",
            ),
            (
                "The Leopard",
                "Giuseppe Tomasi di Lampedusa",
                "14 €",
                "Offers",
                "English",
                "https://covers.openlibrary.org/b/isbn/9780679731214-L.jpg?default=false",
                "Set in 1860s Sicily, this masterpiece follows Prince Don Fabrizio Salina as his aristocratic family faces the sweeping political and social upheaval of Italian unification.",
            ),
            (
                "The Kingdom of Fantasy",
                "Geronimo Stilton",
                "16 €",
                "Kids & Teens",
                "English",
                "https://covers.openlibrary.org/b/isbn/9780545980258-L.jpg?default=false",
                "Join Geronimo Stilton on a thrilling adventure through magical lands of dragons, fairies, and wizards to rescue Blossom, the Queen of the Fairies!",
            ),

            # --- FRENCH (7 books) ---
            (
                "Le Petit Prince",
                "Antoine de Saint-Exupéry",
                "9 €",
                "Kids & Teens",
                "French",
                "https://covers.openlibrary.org/b/isbn/9782070612758-L.jpg?default=false",
                "A poetic fable about a stranded pilot who meets a young prince from a tiny asteroid, offering timeless wisdom about friendship, love, and seeing with the heart.",
            ),
            (
                "L'Étranger",
                "Albert Camus",
                "9 €",
                "Books",
                "French",
                "https://covers.openlibrary.org/b/isbn/9782070360024-L.jpg?default=false",
                "Through the detached eyes of Meursault in French Algiers, Albert Camus delivers a haunting philosophical masterpiece exploring absurdity, alienation, and society's expectations.",
            ),
            (
                "Les Misérables",
                "Victor Hugo",
                "14 €",
                "Books",
                "French",
                "https://covers.openlibrary.org/b/isbn/9780451419439-L.jpg?default=false",
                "Victor Hugo's monumental tale of redemption, justice, and compassion follows former convict Jean Valjean across nineteenth-century France amidst poverty and revolution.",
            ),
            (
                "Madame Bovary",
                "Gustave Flaubert",
                "10 €",
                "Romance",
                "French",
                "https://covers.openlibrary.org/b/isbn/9780140449129-L.jpg?default=false",
                "Restless and dreaming of a grander life, Emma Bovary seeks escape from her quiet provincial marriage through romance and luxury, with tragic consequences.",
            ),
            (
                "Le Comte de Monte-Cristo",
                "Alexandre Dumas",
                "16 €",
                "Books",
                "French",
                "https://covers.openlibrary.org/b/isbn/9780140449266-L.jpg?default=false",
                "Falsely accused and imprisoned for fourteen years, Edmond Dantès escapes, claims a hidden fortune, and plots an elaborate revenge against those who betrayed him.",
            ),
            (
                "La Peste",
                "Albert Camus",
                "11 €",
                "Offers",
                "French",
                "https://covers.openlibrary.org/b/isbn/9780679720218-L.jpg?default=false",
                "When a deadly plague strikes the coastal town of Oran, its residents are cut off from the world and forced to confront fear, solidarity, and human resilience.",
            ),
            (
                "Astérix le Gaulois",
                "René Goscinny",
                "12 €",
                "Comics & Manga",
                "French",
                "https://covers.openlibrary.org/b/isbn/9782012101333-L.jpg?default=false",
                "It is 50 BC and Gaul is entirely occupied by the Romans—except for one small village of indomitable Gauls who rely on a magic potion and the clever Asterix to stay free!",
            ),

            # --- ITALIAN (5 books) ---
            (
                "Il Nome della Rosa",
                "Umberto Eco",
                "15 €",
                "Books",
                "Italian",
                "https://covers.openlibrary.org/b/isbn/9780156001311-L.jpg?default=false",
                "In 1327, Franciscan friar William of Baskerville arrives at a remote Italian abbey to investigate a series of mysterious murders hidden behind ancient manuscripts and secret labyrinths.",
            ),
            (
                "La Divina Commedia",
                "Dante Alighieri",
                "18 €",
                "Books",
                "Italian",
                "https://covers.openlibrary.org/b/isbn/9780142437223-L.jpg?default=false",
                "Dante Alighieri's epic poetic journey through Hell, Purgatory, and Paradise remains one of the greatest works of world literature ever written.",
            ),
            (
                "I Promessi Sposi",
                "Alessandro Manzoni",
                "13 €",
                "Books",
                "Italian",
                "https://covers.openlibrary.org/b/isbn/9780140442748-L.jpg?default=false",
                "Set in seventeenth-century Lombardy under Spanish rule, young lovers Renzo and Lucia must overcome tyranny, separation, and plague to finally be united.",
            ),
            (
                "L'Amica Geniale",
                "Elena Ferrante",
                "15 €",
                "Romance",
                "Italian",
                "https://covers.openlibrary.org/b/isbn/9788866320326-L.jpg?default=false",
                "The unforgettable story of Elena and Lila, two fiercely intelligent girls growing up in a poor neighborhood of 1950s Naples, bound by a lifelong friendship full of rivalry and devotion.",
            ),
            (
                "Io Non Ho Paura",
                "Niccolò Ammaniti",
                "12 €",
                "New Arrivals",
                "Italian",
                "https://covers.openlibrary.org/b/isbn/9781841955476-L.jpg?default=false",
                "During a scorching southern Italian summer, nine-year-old Michele stumbles upon a terrifying secret hidden in an abandoned farmhouse, shattering his childhood innocence forever.",
            ),
        ]
        conn.executemany(
            """
            INSERT INTO books (titre, auteur, prix, category, language, image, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            sample_books,
        )
    conn.commit()
    conn.close()


@app.route("/")
def home():
    selected_category = request.args.get("category", "All")
    selected_lang = request.args.get("lang", "All")
    search_query = request.args.get("q", "").strip()

    conn = get_db_connection()
    query = "SELECT * FROM books WHERE 1=1"
    params = []

    if selected_category != "All":
        query += " AND category = ?"
        params.append(selected_category)

    if selected_lang != "All":
        query += " AND language = ?"
        params.append(selected_lang)

    if search_query:
        query += " AND (titre LIKE ? OR auteur LIKE ?)"
        params.extend([f"%{search_query}%", f"%{search_query}%"])

    books = conn.execute(query, params).fetchall()
    conn.close()

    categories = [
        "All",
        "Books",
        "Romance",
        "Comics & Manga",
        "Kids & Teens",
        "New Arrivals",
        "Stationery",
        "Offers",
    ]
    languages = ["All", "English", "French", "Italian"]

    return render_template(
        "index.html",
        books=books,
        categories=categories,
        languages=languages,
        selected_category=selected_category,
        selected_lang=selected_lang,
        search_query=search_query,
    )


@app.route("/book/<int:book_id>")
def book_detail(book_id):
    conn = get_db_connection()
    book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    conn.close()
    if book is None:
        abort(404)
    return render_template("book_detail.html", book=book)


@app.route("/checkout")
def checkout_page():
    return render_template("checkout.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not username or not email or not password:
            flash("Please fill in all fields.")
            return redirect(url_for("register"))

        hashed_pw = generate_password_hash(password)
        conn = get_db_connection()
        try:
            conn.execute(
                "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                (username, email, hashed_pw),
            )
            conn.commit()
            flash("Account created! You can now log in.")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("This email is already registered.")
            return redirect(url_for("register"))
        finally:
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("home"))
        else:
            flash("Invalid email or password.")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
