# Microteaching 2 · Poster Lab

A 10-minute English web lesson about visual emphasis for PhD students and academic researchers. The teacher navigates eight lesson screens, then shares a classroom QR code. Students edit a supplied HKU Summer Institute poster, submit their designs and peer-review one another. All pages and assets are served from a single Python web service.

## 1. Deploy online using your GitHub repository

**GitHub repository:** https://github.com/Gabrielle-Guo/Microteaching2

1. Extract the ZIP and upload its contents (the files, not the enclosing folder) to the root of your repository. Preserve any unrelated existing files and commit to the branch you want to deploy. Keep the `assets` folder structure. The supplied `render.yaml` can be used as a Render Blueprint, or configure the service manually below.
2. Sign in at https://dashboard.render.com/ and connect your GitHub account. Select **New → Web Service**, connect `Gabrielle-Guo/Microteaching2`, and select the branch containing this project.
3. Choose **Python**, build command `pip install -r requirements.txt`, start command `python server.py`, and (for a short test) a Free instance if available. Add environment variable `TEACHER_PASSWORD` with a strong password you choose yourself. Do NOT commit this password to GitHub. Set health check path to `/health`. Deploy. Render supplies `PORT` and `RENDER_EXTERNAL_URL`; the app uses its actual public URL for student QR codes. If necessary set `PUBLIC_URL` to your deployed HTTPS URL (without a trailing slash).
4. Open the generated service URL (`https://<your-service>.onrender.com`) in your teacher's browser. Click **Classroom setup**, enter the teacher password, then start a classroom. The sixth page shows the actual QR code. Scan from a separate phone on cellular or another Wi-Fi, make an edit, submit a test poster, verify it appears, then test feedback. Delete that test classroom and create a fresh one before teaching.

GitHub Pages alone serves static HTML/CSS/JS and cannot execute `server.py`. Do not use a `github.io` Pages URL for the live submission workflow unless you add a separate compatible backend. This project uses a single web service so no cross-origin or separate database setup is required.

## 2. Try locally

Python 3.10+ recommended. From this directory:

```sh
python3 -m pip install -r requirements.txt
python3 server.py
```

Open http://localhost:8000. The local teacher password is printed in the terminal if you have not set `TEACHER_PASSWORD`. A phone on the same reachable Wi-Fi can scan the QR; the teacher computer must permit incoming access on the chosen port. On a university Wi-Fi client isolation may block device-to-device access: use the deployed HTTPS service instead. Keep the terminal running. On Windows, use `py` instead of `python3` if needed.

## 3. Teach in 10 minutes

| Screen | Time | Purpose |
|---|---|---|
| 01 | 0:00–1:00 | Compare image-led and title-led fictional PhD seminar posters; discuss strengths and limitations. |
| 02 | 1:00–1:20 | Display measurable learning outcomes. |
| 03 | 1:20–2:15 | Explain focal point, hierarchy and the communication goal. |
| 04 | 2:15–3:15 | Demonstrate scale, contrast, position and white space. |
| 05 | 3:15–3:45 | Introduce the supplied HKU Summer Institute poster and its six editable elements. |
| 06 | 3:45–6:45 | Scan, work in pairs, drag and resize elements, choose intended emphasis and submit. Live gallery appears below QR. |
| 07 | 6:45–9:15 | Five-second peer test, two design-choice explanations, readability check, one suggestion, teacher reveal, revision and resubmission. |
| 08 | 9:15–10:00 | Exit question and summary. |

Start the classroom before the lesson. Use the numbered navigation, left/right arrows, or Previous/Next; start the elapsed timer at the beginning. Speaker notes toggle on/off. On screen 6 the gallery polls every two seconds; screen 7 shows the same gallery. Click a poster for the class critique. The teacher can reveal intended emphasis after asking for observations, download individual PNGs, remove a submission, close/reopen submissions, or delete the classroom.

Students use a nickname or group number, not a full name. Each browser tab has its own submission identity; revising and submitting again in the same tab updates its poster. The editor keeps its current draft in session storage so returning from the gallery can restore it. Students can see the class gallery and submit written peer feedback. All submitted feedback is visible to anyone with the classroom link. Keep submissions open during revision. Close submissions afterwards; download desired PNGs before deleting the room.

## 4. Data, security and limitations

- Room links contain a random, hard-to-guess token; room access is by possession of the link, not formal authentication. The teacher's administrative token is separate. Do not publish class links outside the class, use confidential information, or enter real names. Use one class per session. Room creation requires a teacher password, submissions are capped at 60 posters and reviews at 240 per room. Teacher controls are protected by the separate admin token. This is a small classroom prototype, not a hardened public service.
- Data are stored in SQLite on the web service. Each classroom expires after eight hours; expired rooms are deleted when a new room is created. Teachers can delete their classroom immediately. Render's free service can spin down and lose its local database on restart/redeploy, so open and test it before class and download student posters at the end. For long-term storage use persistent disk or a managed database and appropriate school data governance.
- The server uses the current real deployed URL to generate QR codes. There is no fixed or fabricated public QR code in the project.
- The opening seminar is a fictional teaching example. The activity uses the supplied HKU Summer Institute poster (extracted artwork, re-created text and decorative elements). Its dates remain those shown on the supplied image. This is not an official HKU publication. Check permission to redistribute the supplied poster artwork before uploading it to a public repository or site.
- API handlers have been tested directly for creation, QR, submit/update, review, image retrieval, room isolation, password/teacher authorization, locking and deletion. JS syntax was checked. The current execution environment blocked real HTTP browser navigation, so a genuine two-device test of the deployed application remains required.

References: [Render web services](https://render.com/docs/web-services), [Render free limitations](https://render.com/docs/free), [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/about-github-pages).
