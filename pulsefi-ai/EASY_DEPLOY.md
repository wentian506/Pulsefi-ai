# EASY_DEPLOY.md — Vercel + Railway + Supabase + Firebase

The stack: **frontend on Vercel, backend on Railway, database on Supabase
(Postgres), auth + file storage on Firebase.** Follow top to bottom, check
each box. ~20-25 minutes.

You'll open 4 websites, in this order: **GitHub → Firebase → Supabase → Railway → Vercel**.
Keep each one open in its own browser tab so you can copy values between them.

---

## Part A — Put the code on GitHub (5 min)

- [ ] **A1.** Go to [github.com/new](https://github.com/new). Name the repo
  `pulsefi-ai`. Leave everything else default (don't check "Add a README").
  Click **Create repository**.

- [ ] **A2.** Unzip the project, open a terminal:
  ```bash
  cd pulsefi-ai
  ```

- [ ] **A3.** Run the helper script — it does the local git commands for you:
  ```bash
  bash setup-git.sh
  ```

- [ ] **A4.** Copy the 3 commands the script prints at the end, replace
  `YOUR-USERNAME`, and run them:
  ```bash
  git remote add origin https://github.com/YOUR-USERNAME/pulsefi-ai.git
  git branch -M main
  git push -u origin main
  ```

- [ ] **A5. Check it worked:** refresh your GitHub repo page — you should see
  `backend`, `frontend`, and `database` folders.

---

## Part B — Firebase (login + file storage) (5 min)

- [ ] **B1.** [console.firebase.google.com](https://console.firebase.google.com) → **Add project** → name it anything → **Create project**.

- [ ] **B2.** Left menu → **Build → Authentication** → **Get started** →
  enable **Google** → enable **Email/Password**.

- [ ] **B3.** Left menu → **Build → Storage** → **Get started** → accept the
  default rules → choose a location → **Done**. Note the bucket name shown
  at the top (looks like `your-project.appspot.com`) — you'll need it soon.

- [ ] **B4.** ⚙️ **Project settings** → scroll to **Your apps** → click `</>`
  (web) → nickname it → **Register app**. A `firebaseConfig = {...}` box
  appears — **keep this tab open**, you'll copy 6 values out of it in Part E.

- [ ] **B5.** Still in Project settings → **Service accounts** tab →
  **Generate new private key** → **Generate key**. A file downloads. Open it,
  **select all, copy everything** — you'll paste this whole thing in Part D.

---

## Part C — Supabase (the database) (3 min)

- [ ] **C1.** [supabase.com](https://supabase.com) → sign in → **New Project**
  → pick an organization → name it `pulsefi-ai` → set a database password
  (save it somewhere) → choose a region → **Create new project**. Takes
  ~2 minutes to provision.

- [ ] **C2.** Once it's ready: **Project Settings** (gear icon) → **Database**
  → scroll to **Connection string** → **URI** tab → copy it. It looks like
  `postgresql://postgres:[YOUR-PASSWORD]@db.xxxxxxxxxxxx.supabase.co:5432/postgres`

- [ ] **C3.** Paste your actual database password in place of
  `[YOUR-PASSWORD]` in that string. **Keep this — you need it in Part D.**

You don't need to create any tables — the backend does that automatically
the first time it connects.

---

## Part D — Railway (the backend) (5 min)

- [ ] **D1.** [railway.app](https://railway.app) → sign in with GitHub →
  **New Project** → **Deploy from GitHub repo** → choose `pulsefi-ai`.

- [ ] **D2.** Click the service box → **Settings** tab → find **Root
  Directory** → type `backend` → saves automatically.

- [ ] **D3.** Click the **Variables** tab and add these one at a time:

  | Name | Value |
  |---|---|
  | `DATABASE_URL` | the connection string from C3 |
  | `USE_GOOGLE_VISION` | `false` |
  | `FRONTEND_ORIGIN` | `https://placeholder.com` *(you'll fix this in Part F)* |
  | `FIREBASE_STORAGE_BUCKET` | the bucket name from B3 |
  | `FIREBASE_SERVICE_ACCOUNT_JSON` | paste the whole file from B5 |

- [ ] **D4.** Wait for the deploy to turn green. First deploy takes a few
  minutes — Railway is installing Tesseract, installing Python packages,
  *and* training the AI models, all automatically.

- [ ] **D5.** Once green: **Settings** tab → **Networking** → **Generate
  Domain**. Copy the URL (looks like `https://pulsefi-xxxx.up.railway.app`)
  — **you need this for Part E.**

- [ ] **D6. Check it worked:** open `<that-url>/docs` — you should see an
  API documentation page, not an error.

---

## Part E — Vercel (the frontend) (5 min)

- [ ] **E1.** [vercel.com](https://vercel.com) → sign in with GitHub →
  **Add New → Project** → import `pulsefi-ai`.

- [ ] **E2.** Click **Edit** next to "Root Directory" → select `frontend`.

- [ ] **E3.** Open **Environment Variables** and add these 7 (grab the
  Firebase ones from the `firebaseConfig` box you kept open in B4):

  | Name | Value |
  |---|---|
  | `NEXT_PUBLIC_API_URL` | the Railway URL from D5 |
  | `NEXT_PUBLIC_FIREBASE_API_KEY` | `apiKey` from firebaseConfig |
  | `NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN` | `authDomain` from firebaseConfig |
  | `NEXT_PUBLIC_FIREBASE_PROJECT_ID` | `projectId` from firebaseConfig |
  | `NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET` | `storageBucket` from firebaseConfig |
  | `NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID` | `messagingSenderId` from firebaseConfig |
  | `NEXT_PUBLIC_FIREBASE_APP_ID` | `appId` from firebaseConfig |

- [ ] **E4.** Click **Deploy**. ~2 minutes.

- [ ] **E5.** Copy the live URL Vercel gives you — **you need it for Part F.**

---

## Part F — Connect the last wire (2 min)

- [ ] **F1.** Go back to **Railway** → your backend service → **Variables**.
- [ ] **F2.** Edit `FRONTEND_ORIGIN` → replace the placeholder with your real
  Vercel URL from E5 (no trailing slash).
- [ ] **F3.** Railway redeploys automatically. Wait for it to turn green again.

---

## Part G — Test it (2 min)

- [ ] **G1.** Open your Vercel URL from E5.
- [ ] **G2.** Click **Register**, fill in the form, create your business.
- [ ] **G3.** You should land on a Dashboard with real numbers.
- [ ] **G4.** Click **Living Identity** and click on any node — you should
  see a written explanation, not a loading spinner forever.
- [ ] **G5.** Supabase → your project → **Table Editor** → you should see a
  `users` row and a `businesses` row with real data — confirms the database
  side is genuinely working, not mocked.

**If G1–G5 all worked: you're done, the app is genuinely live.** 🎉

---

## If something's stuck

| Symptom | Fix |
|---|---|
| Vercel page loads but nothing happens after Register | `NEXT_PUBLIC_API_URL` is wrong or missing `https://` — check E3 |
| "CORS error" in browser console | `FRONTEND_ORIGIN` on Railway doesn't exactly match your Vercel URL — check Part F |
| Google sign-in popup blocked | Firebase → Authentication → Settings → Authorized domains → add your Vercel domain |
| Railway deploy fails | Click into the failed deployment → read the red text — usually a missing Variable from D3, or a typo'd `DATABASE_URL` |
| "password authentication failed" in Railway logs | The password in `DATABASE_URL` doesn't match what you set in C1 — copy it again from Supabase, it's easy to mistype |
| Upload fails with an OCR error | Confirms Tesseract didn't install — check Root Directory is set to `backend`, not the repo root (D2), so Railway picks up `nixpacks.toml` |
| Everything loads but is slow the first time | Normal — free-tier hosts "sleep" after inactivity and take a few seconds to wake up |
