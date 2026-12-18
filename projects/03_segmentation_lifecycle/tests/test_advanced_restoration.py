import pandas as pd
from src.rfm import assign_rfm_segments
from src.clustering import run_kmeans

def test_segments():
    assert assign_rfm_segments(pd.DataFrame({"RFM_SCORE":["555","444","511","111"]})).RFM_SEGMENT.tolist()==["Champions","Loyal","New","Hibernating"]

def test_clusters():
    df=pd.DataFrame({"recency_days":[1,2,3,100,101,102],"frequency":[20,21,22,1,2,3],"monetary":[200,210,220,10,11,12]})
    _, a, _=run_kmeans(df,k_range=range(2,3))
    _, b, _=run_kmeans(df,k_range=range(2,3))
    assert a.cluster.tolist()==b.cluster.tolist()
    assert a.cluster.nunique()==2
    assert a.cluster.iloc[:3].nunique()==a.cluster.iloc[3:].nunique()==1
