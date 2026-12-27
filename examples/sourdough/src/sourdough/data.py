"""Made-up starters, each measured on several days. The starter is the unit, not the day."""

import numpy as np
import pandas as pd


def make_starters(starters: int, days: int, generator: np.random.Generator) -> pd.DataFrame:
    protein = generator.normal(12, 1.2, starters)
    hydration = generator.normal(75, 8, starters)
    temperature = generator.normal(24, 2.5, starters)
    vigour = 0.5 * (protein - 12) / 1.2 + 0.3 * (hydration - 75) / 8 + 0.9 * (temperature - 24) / 2.5
    doubles = (vigour + generator.logistic(size=starters) > 0.4).astype(int)

    one_day = pd.DataFrame(
        {
            "starter": np.arange(starters),
            "doubles": doubles,
            "protein": protein,
            "hydration": hydration,
            "temperature": temperature,
        }
    )
    rows = one_day.loc[one_day.index.repeat(days)].reset_index(drop=True)
    rows["hydration"] += generator.normal(0, 3, len(rows))
    rows["temperature"] += generator.normal(0, 1, len(rows))
    return rows
