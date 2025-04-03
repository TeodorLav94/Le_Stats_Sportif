import csv

class DataIngestor:
    """
        Class to ingest data from a CSV file and store it in a dictionary.
    """
    def __init__(self, csv_path: str, logger):
        logger.info("Initializing data ingestor")
        self.data = {}
        self.csv_path = csv_path

        self.questions_best_is_min = [
            'Percent of adults aged 18 years and older who have an overweight classification',
            'Percent of adults aged 18 years and older who have obesity',
            'Percent of adults who engage in no leisure-time physical activity',
            'Percent of adults who report consuming fruit less than one time daily',
            'Percent of adults who report consuming vegetables less than one time daily'
        ]

        self.questions_best_is_max = [
            'Percent of adults who achieve at least 150 minutes a week of moderate-intensity'
            'aerobic physical activity or 75 minutes a week of vigorous-intensity aerobic'
            'activity (or an equivalent combination)',
            'Percent of adults who achieve at least 150 minutes a week of moderate-intensity'
            'aerobic physical activity or 75 minutes a week of vigorous-intensity aerobic physical'
            'activity and engage in muscle-strengthening activities on 2 or more days a week',
            'Percent of adults who achieve at least 300 minutes a week of moderate-intensity'
            'aerobic' 
            'physical activity or 150 minutes a week of vigorous-intensity aerobic activity'
            '(or an equivalent combination)',
            'Percent of adults who engage in muscle-strengthening activities on 2 or more days'
            'a week',
        ]

    def process_csv(self):
        """
            Processes the CSV file and stores the data in a dictionary.
        """
        with open(self.csv_path, mode='r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file)
            for row in csv_reader:
                question_text = row.get("Question")
                state_name = row.get("LocationDesc")
                strat_cat = row.get("StratificationCategory1")
                strat_val = row.get("Stratification1")
                try:
                    value = float(row.get("Data_Value"))
                except (TypeError, ValueError):
                    continue

                state_info = self.data.setdefault(question_text, {}).setdefault(state_name, {})
                state_info.setdefault("Data_Value", []).append(value)

                strat_key = f"('{strat_cat}', '{strat_val}')"
                state_info.setdefault(strat_key, []).append(value)
