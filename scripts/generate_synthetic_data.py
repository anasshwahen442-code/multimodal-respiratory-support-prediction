"""Generate a tiny non-clinical synthetic example for pipeline testing."""
from pathlib import Path
import pandas as pd

out=Path(__file__).parents[1]/"data/synthetic"
out.mkdir(exist_ok=True)
episodes=pd.DataFrame({"patient_id":["SYN001","SYN002"],"ambulance_episode_id":["E001","E002"],"call_time":["2026-01-01T10:00:00","2026-01-01T11:00:00"],"first_contact_time":["2026-01-01T10:05:00","2026-01-01T11:03:00"],"departure_time":["2026-01-01T10:25:00","2026-01-01T11:20:00"],"arrival_ed_time":["2026-01-01T10:55:00","2026-01-01T11:50:00"],"transport_duration_min":[30,30],"scene_type":["home","public"],"crew_level":["advanced","advanced"],"receiving_hospital":["SYNTH_HOSP","SYNTH_HOSP"]})
episodes.to_csv(out/"ambulance_episode_synthetic.csv",index=False)
print(f"Wrote {len(episodes)} synthetic episodes to {out}")
