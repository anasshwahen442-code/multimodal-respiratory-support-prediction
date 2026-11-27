$ErrorActionPreference = "Stop"
python scripts/validate_schema.py
python scripts/generate_synthetic_data.py
python -m src.build_cohort
Write-Host "Multimodal respiratory-support prototype checks completed."
