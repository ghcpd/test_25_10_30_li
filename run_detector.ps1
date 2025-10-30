# Run the detector against the main dataset and save report
.\.venv\Scripts\Activate; python -m ambiguous_detector.detector .\team_discussions.json .\reports\report.json; Write-Host "Done"