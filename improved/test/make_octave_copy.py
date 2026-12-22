"""Write test/work/authors_octave.m: the authors' script with only the parts GNU Octave lacks replaced.

Replaced: lines 63 to 82 (the import of the second sheet, by xlsread on the same cells) and lines 136 to the end (the
plots, by a dump of the computed series). Lines 1 to 62 and 83 to 135, all of the model, run as the authors wrote them.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
if not (ROOT / "inputs" / "ai_pricing_model.m").exists():
    raise SystemExit("inputs/ai_pricing_model.m is missing: the authors' script, from their GitHub repository "
                     "jonathanjadams/rise-of-ai-pricing-theory. Run python3 code/fetch_inputs.py")
src = (ROOT / "inputs" / "ai_pricing_model.m").read_text().splitlines()
assert src[62].startswith("opts = spreadsheetImportOptions") and src[81].startswith("clear opts tbl")
assert src[135].startswith("%% time plots")
sheet = ["[~, ~, raw2] = xlsread('Moments_for_Model.xlsx','Cross-Section-2023','A2:H21');",
         "raw2 = reshape([raw2{:}],size(raw2)); logsales_avg = raw2(:,2); g_share = raw2(:,3); g_adoption = raw2(:,4);"]
dump = ["f = fopen('octave_time.csv','w'); fprintf(f,'year,trend,model_adoption,model_share\\n');",
        "fprintf(f,'%d,%.17g,%.17g,%.17g\\n',[Year q_trend adopt_qvec share_qvec]'); fclose(f);",
        "f = fopen('octave_cross.csv','w');",
        "fprintf(f,'mu,share_2010,revenue_2010,markup_2010,share_2023,revenue_2023,markup_2023\\n');",
        "fprintf(f,'%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\\n',[data_msize; share_msize_2010; revenue_msize_2010; "
        "markup_msize_2010; share_msize_2023; revenue_msize_2023; markup_msize_2023]); fclose(f);"]
work = ROOT / "test" / "work"
work.mkdir(exist_ok=True)
(work / "authors_octave.m").write_text("\n".join(["pkg load io"] + src[:62] + sheet + src[82:135] + dump) + "\n")
(work / "Moments_for_Model.xlsx").write_bytes((ROOT / "inputs" / "Moments_for_Model.xlsx").read_bytes())
