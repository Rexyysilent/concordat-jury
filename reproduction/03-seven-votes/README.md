# Sharp bounds for seven-vote plurality

The editable note is in paper/seven_vote_bounds.md. The source histograms and attribution are in data/. Recorded verification output is in checks/. Run from the unpacked archive root with Python 3. The finite-cap solver uses only the standard library. Install SymPy for the unrestricted solver and phase certificates, and PyArrow for the empirical analysis. The verified versions were SymPy 1.14.0 and PyArrow 26.0.1.

## Calculate bounds

    python code/verify7.py 2/5 1/2 4
    python code/unbounded7.py 403/1000 1/2

The inputs are the one-call correct probability, the probability of two matching labels conditional on two wrong draws, and the wrong-label cap (finite solver only). Supply exact rationals or decimal strings. The unrestricted solver handles countable wrong-answer alphabets and includes diffuse limits.

## Verify the theorems and examples

    python code/verify7.py --self-test
    python code/unbounded7.py --self-test
    python code/check_decisions.py
    python code/check_support.py
    python code/diffuse_transition.py
    python code/check_nine.py

check_support.py establishes the 1,147-label example using exact signs and independently enumerates the smaller cap. diffuse_transition.py checks the critical transition and a second, 148-label example. check_nine.py enumerates outcomes on three wrong labels.

## Reproduce the data analysis

    python code/ding_seven.py data/answer_distributions_deid.parquet
    python code/compare_information.py data/answer_distributions_deid.parquet
    python code/empirical_bounds.py data/answer_distributions_deid.parquet

The first command counts seven-vote outcomes under independent resampling and uniform distinct subsets. The second gives bounds using the correct fraction and observed cap. The third adds the collision constraint and checks the actual with-replacement score against its exact per-pool interval. The decision counts use exact comparisons. Summary percentages are rounded.

## Render the note

The precomputed phase diagram is included. To redraw it, use Python with Matplotlib and NumPy and run python paper/plot_phases.py. The PDF build uses Pandoc, Node.js, Playwright with Chromium, and Latin Modern Math or another installed MathML font. Run bash paper/build.sh. Set CHROMIUM_PATH to a local Chromium executable if Playwright is using a system browser.
