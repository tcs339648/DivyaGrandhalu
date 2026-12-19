# Divya Granth – a spiritual book library app

Put a PDF in the `books` folder and it shows up in the app. You don't need to change any code.

```
divya-granth/
├── app.py               ← the app (edit APP_NAME / TAGLINE at the top)
├── requirements.txt     ← packages Streamlit needs
├── .streamlit/config.toml  ← saffron colour theme
├── books/               ← YOUR PDFs GO HERE (5 sample books included – delete them)
└── assets/              ← optional: shiva.png and vishnu.png for the header
```

---

## Part A – Put it on GitHub (one time, about 10 minutes)

1. Create a free account at **github.com**.
2. Click **+ → New repository**. Name it `divya-granth`, choose **Public**, and click **Create repository**.
3. On the empty repo page, click **uploading an existing file**.
4. Unzip `divya-granth.zip` on your computer. Drag **everything inside the folder** into the browser
   (app.py, requirements.txt, README.md, and the books, assets and .streamlit folders), then click **Commit changes**.
   *Tip:* Windows hides folders that start with a dot. If `.streamlit` doesn't upload, skip it. The app works without it.
5. Open `app.py` on GitHub, click the ✏️ pencil, change `APP_NAME` and `TAGLINE` (your name), and click **Commit changes**.

## Part B – Test it on Streamlit (free)

1. Go to **share.streamlit.io** and click **Continue with GitHub**.
2. Click **Create app → Deploy a public app from GitHub**.
3. Repository: `your-username/divya-granth`, Branch: `main`, Main file: `app.py`.
4. Optional: choose a web address such as `divyagranth.streamlit.app`. Then click **Deploy**.
5. Wait 2–3 minutes. The app opens. Open the same link on your phone to test it there.

## Part C – Adding a new book (every time)

1. On GitHub, open the **books** folder → **Add file → Upload files**.
2. Drag in the PDF and click **Commit changes**.
3. Within about a minute the Streamlit app restarts and the book appears.

Notes:
- The **file name becomes the title**: `Shiva_Mahima.pdf` → "Shiva Mahima".
  If you set a Title in the PDF's properties, that title is used instead.
- The **cover is the first page** of the PDF.
- To **replace** a book, upload a file with the same name. To **remove** one, open it in GitHub and delete it.
- GitHub accepts files up to **100 MB** each when uploaded through the website (25 MB through some browsers).
  Compress very large PDFs first.

## Part D – Your own pictures of Lord Shiva and Lord Vishnu (optional)

Upload `shiva.png` and `vishnu.png` (or .jpg) into the `assets` folder. They replace the
built-in Trishul and Sudarshan Chakra emblems in the header. Square images about 400×400 px look best.
Use pictures you painted, bought, or have permission to use.

## Part E – Run it on your own computer (optional)

```
pip install -r requirements.txt
streamlit run app.py
```

---

## Going to the Google Play Store – what changes

A Streamlit app is a **website**, so it can't be uploaded to the Play Store as it is. The Streamlit
stage is for testing the design and the "upload PDF → appears" workflow with family and readers.

For the Play Store, the usual low-cost path is:

1. Build the same library as a small static web app (HTML + PDF.js) that reads the **same `books`
   folder on GitHub**, so you keep the same workflow.
2. Host it free on **GitHub Pages**.
3. Wrap it into an Android app (.aab) with **PWABuilder.com** (free, no Android coding).
4. Create a **Google Play Console** developer account (one-time US$25 fee).
5. New personal accounts must run a **closed test with at least 12 testers for 14 days in a row**
   before going public. Line up friends or family early.
6. Prepare the store listing: app icon (512×512), feature graphic (1024×500), 2+ phone screenshots,
   short and full description, and a privacy-policy page (one simple page is enough for this app).
7. Promote the closed test to **Production** after Google approves it.
