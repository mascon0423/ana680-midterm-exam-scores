# ANA 680 midterm — Exam score classifier

[Render application](https://ana680-midterm-exam-scores-mi0z.onrender.com) · [Vercel backup](https://ana680-midterm-exam-scores.vercel.app) · [GitHub Actions](https://github.com/mascon0423/ana680-midterm-exam-scores/actions)

The free Render service may take a minute to wake after inactivity. If it is unavailable, open the Vercel backup.
[Check service health](https://ana680-midterm-exam-scores-mi0z.onrender.com/health) or [check the backup](https://ana680-midterm-exam-scores.vercel.app/health).

This Flask demonstration predicts the five coded labels in the Kaggle
`race/ethnicity` column using only math, reading and writing scores.
Use hypothetical scores. These labels do not identify a person's ethnicity.
The model is unsuitable for decisions about students.

## Training and results

[Students Performance in Exams](https://www.kaggle.com/datasets/spscientist/students-performance-in-exams)
by spscientist contains 1,000 rows. Version 1 has no missing values. The
Kaggle listing does not specify a redistribution license, so the repository
omits the CSV. The training script verifies its SHA-256 checksum.

I used multiclass logistic regression because it provides a simple baseline
for three numeric predictors and five labels. The split uses seed 42 and
preserves class proportions. A pipeline fits the scaler on training data
within each fold. Five-fold validation on 800 training records averaged
33.62%. The final pipeline was fitted on those 800 rows and evaluated on
the remaining 200.

| Actual / predicted | A | B | C | D | E |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 0 | 0 | 11 | 6 | 1 |
| B | 0 | 0 | 33 | 4 | 1 |
| C | 0 | 2 | 47 | 14 | 1 |
| D | 0 | 0 | 28 | 20 | 4 |
| E | 0 | 0 | 17 | 4 | 7 |

The model classified 74 of 200 records correctly (37%). Always predicting
Group C, the most common training label, would get 64 right (32%).
That five-point difference represents ten more correct predictions. The
classifier missed every A and B case, so the overall score hides substantial
differences across labels. The exercise demonstrates deployment.

## Run and test

Use Python 3.12. The included model was trained by this repository's
`train.py`. Only load trusted pickle files.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v
.venv/bin/python app.py
```

Open http://127.0.0.1:5000 and select **Predict dataset label** after
entering all three scores. The examples verify the software's behavior.

| Math | Reading | Writing | Expected output |
| ---: | ---: | ---: | --- |
| 70 | 90 | 90 | Group C |
| 95 | 75 | 75 | Group E |

To retrain, extract the original StudentsPerformance.csv beside train.py,
run `.venv/bin/python train.py` and repeat the tests. Commit the updated
model with any training changes. No personal identifiers are requested.
The application does not save submissions.

## Continuous integration and deployment

The GitHub Actions workflow in `.github/workflows/deploy.yaml` runs on pushes
and pull requests to main. It tests the committed pipeline, downloads the
public Kaggle archive, retrains in the runner and tests again. A failed
download, checksum mismatch or failed test blocks the update. The runner's
temporary model does not overwrite the repository.

The four tests cover the form and health endpoint, both example predictions,
score limits, and rejection of missing, extra or duplicate inputs.

The course permits equivalent hosting services. Render runs the Flask app
with Gunicorn. Vercel serves the same Flask routes and saved pipeline as a
Python function. Both provide public HTTPS access without requiring an account
to test the form. The same examples and input limits apply to both URLs.

The free Render configuration in `render.yaml` supports the same Flask and
Gunicorn service as the included Procfile. Connect the Render GitHub App to
this repository and create a Blueprint on main. Review the free plan before
applying. Render waits for passing checks on new commits, repeats the tests
and starts the versioned model. No deployment credentials are stored in Git.
Verify the deployed commit in Render Events and check `/health` for
`{"status":"ok"}`. Test both examples above. If a release fails, inspect
the CI and service logs, revert the faulty commit and let CI retest.
