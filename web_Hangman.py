import os
from pathlib import Path

from flask import Flask, render_template, request, session

BASE_DIR = Path(__file__).resolve().parent

app = Flask(__name__, template_folder=str(BASE_DIR / "templates"))
app.secret_key = os.environ.get("SECRET_KEY", "hangman_secret")

HANGMAN_STAGES = [
    """ +---+
 |   |
     |
     |
     |
     |
=========""",
    """ +---+
 |   |
 O   |
     |
     |
     |
=========""",
    """ +---+
 |   |
 O   |
 |   |
     |
     |
=========""",
    """ +---+
 |   |
 O   |
/|\\  |
     |
     |
=========""",
    """ +---+
 |   |
 O   |
/|\\  |
/    |
     |
=========""",
    """ +---+
 |   |
 O   |
/|\\  |
/ \\  |
     |
=========""",
]


@app.route('/', methods=['GET', 'POST'])
def index():
    if 'size' not in session:
        session['size'] = '16px'
    if 'dyslexic_font' not in session:
        session['dyslexic_font'] = False

    if request.method == 'GET' or request.form.get('reset'):
        session['word'] = ""
        session['cat'] = ""
        session['dash'] = []
        session['lives'] = 5
        session['d'] = ""
        return render_template(
            'index.html',
            state='setup',
            size=session['size'],
            dyslexic_font=session['dyslexic_font'],
        )

    if request.form.get('size_choice'):
        session['size'] = request.form.get('size_choice')

    if request.form.get('toggle_dyslexic'):
        session['dyslexic_font'] = not session.get('dyslexic_font', False)

    if request.form.get('setup_game'):
        word = request.form.get('word', '').upper()
        session['word'] = word
        session['cat'] = request.form.get('category', '')
        session['dash'] = ["_"] * len(word)
        session['lives'] = 5
        session['d'] = ""
        return render_template(
            'index.html',
            state='play',
            size=session['size'],
            figure=HANGMAN_STAGES[0],
            dyslexic_font=session['dyslexic_font'],
        )

    if not session.get('word'):
        return render_template(
            'index.html',
            state='setup',
            size=session['size'],
            dyslexic_font=session['dyslexic_font'],
        )

    if request.form.get('guess'):
        let = request.form.get('letter', '').upper()
        word = session.get('word', '')
        dash = session.get('dash', [])

        if let in word:
            for index, char in enumerate(word):
                if char == let:
                    dash[index] = let
            session['dash'] = dash
            session['d'] = f"{let} is in the word."
        else:
            session['lives'] = session.get('lives', 5) - 1
            session['d'] = f"{let} is not in the word."

    status = "play"
    if session.get('word') and "_" not in session.get('dash', []):
        status = "win"
    elif session.get('lives', 0) <= 0:
        status = "lose"

    wrong_guesses = max(0, 5 - session.get('lives', 5))
    figure = HANGMAN_STAGES[min(wrong_guesses, len(HANGMAN_STAGES) - 1)]

    return render_template(
        'index.html',
        state=status,
        size=session['size'],
        figure=figure,
        dyslexic_font=session['dyslexic_font'],
    )


if __name__ == '__main__':
    app.run(
        debug=os.environ.get("FLASK_DEBUG", "").lower() in {"1", "true", "yes"},
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
    )
