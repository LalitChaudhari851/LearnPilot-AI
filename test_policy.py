import sys
import traceback
from ml.experiments.policy_experiments import PolicyExperiments
from reports.experiment_report_generator import ExperimentReportGenerator

try:
    print("Running experiments...")
    pe = PolicyExperiments()
    res = pe.run_comparison(n_students=5, n_episodes=2)
    print("Experiments finished.")
    
    print("Generating report...")
    gen = ExperimentReportGenerator()
    path = gen.generate_policy_comparison_report(res)
    print(f"Report path: {path}")
except Exception as e:
    traceback.print_exc()
    sys.exit(1)
