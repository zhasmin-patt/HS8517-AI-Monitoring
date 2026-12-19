"""Actual local inference with six explicitly synthetic classification scenarios."""
import csv
from pathlib import Path
from sources import label
from qwen_local import load_model
scenarios=[
    ("USA","US government announces a new import ban on telecommunications network equipment","negative-high"),
    ("USA","US operators announce expansion of nationwide 5G broadband coverage","relevant"),
    ("USA","US football team wins a friendly match","irrelevant"),
    ("Germany","Germany imposes new tariffs on imported telecom network equipment","negative-high"),
    ("Germany","German city funds new fibre-optic broadband infrastructure","relevant"),
    ("Germany","German museum opens a new art exhibition","irrelevant"),
]
def main():
    load_model()
    inputs=[{"country":c,"title":t} for c,t,e in scenarios]
    label(inputs)
    out=Path("out/qwen_test")
    out.mkdir(parents=True,exist_ok=True)
    with (out/"Qwen_Test.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f);writer.writerow(["country","synthetic_headline","expected","qwen_label","match"])
        for (country,title,expected),item in zip(scenarios,inputs):
            predicted=item.get("label","unclassified")
            writer.writerow([country,title,expected,predicted,predicted==expected])
            print(country,predicted,"expected",expected,title)
    score=sum(x.get("label")==s[2] for x,s in zip(inputs,scenarios))
    print(f"Qwen-assisted pipeline smoke test: {score}/{len(scenarios)} scenarios matched. Synthetic inputs are not actual news. Product gates and Qwen are both included.")
    if any("label" not in x for x in inputs):raise RuntimeError("Qwen could not classify all scenarios")
if __name__=="__main__":main()
