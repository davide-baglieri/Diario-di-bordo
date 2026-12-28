# Diario di bordo

## Cartelle
- `pages/`: scansioni `01s.jpg`, `01d.jpg`, `02s.jpg`... (s = sinistra, d = destra)
- `sources/`: allegati `01s_POL_01.jpg`, con titolo facoltativo `01s_POL_01_Uscita-sul-campo.jpg`
  - `POL` polaroid (immagine), `PIT` post-it (`.txt` o immagine)
  - `IMM` immagine o fotocopia, `DOC` blocchetto di fogli (PDF): si aprono dai segnalibri

## Sul computer
    pip install -r requirements.txt
    streamlit run app.py     # versione web in locale
    python app.py            # crea diario.html, apribile anche senza internet

## Online
1. Crea un repository su GitHub e carica tutti i file, comprese le cartelle `pages` e `sources`.
2. Accedi a share.streamlit.io con GitHub e crea una nuova app.
3. Scegli il repository, il ramo `main` e il file `app.py`, poi avvia il deploy.

Se il diario contiene riflessioni personali o volti, usa un repository privato e un'app privata.
