import pandas as pd
import os

def process_weekly_difference(df_previous, df_current, previous_file_name, save_dir):
    """
    Process weekly difference between previous and current CSVs with 2-decimal precision.
    """

    # -------------------------------------------------------
    # Standardize account_number
    # -------------------------------------------------------
    df_previous["account_number"] = df_previous["account_number"].astype(str).str.strip()
    df_current["account_number"] = df_current["account_number"].astype(str).str.strip()

    # -------------------------------------------------------
    # Standardize created_at (remove time portion)
    # -------------------------------------------------------
    df_previous["created_at"] = pd.to_datetime(df_previous["created_at"]).dt.date
    df_current["created_at"] = pd.to_datetime(df_current["created_at"]).dt.date

    # -------------------------------------------------------
    # Group current file
    # -------------------------------------------------------
    current_grouped = (
        df_current.groupby(["account_number", "created_at"])["amount"]
        .sum()
        .reset_index()
        .rename(columns={"amount": "Current_Value"})
    )

    # Remove old Current_Value if exists
    df_previous = df_previous.drop(columns=["Current_Value"], errors="ignore")

    # -------------------------------------------------------
    # Merge previous and current
    # -------------------------------------------------------
    df_previous = df_previous.merge(
        current_grouped,
        on=["account_number", "created_at"],
        how="left"
    )

    df_previous["Current_Value"] = df_previous["Current_Value"].fillna(0)
    df_previous["amount"] = df_previous["amount"].fillna(0)

    # -------------------------------------------------------
    # Round values to 2 decimals BEFORE comparison
    # -------------------------------------------------------
    df_previous["amount_2d"] = df_previous["amount"].round(2)
    df_previous["current_2d"] = df_previous["Current_Value"].round(2)

    # Calculate Change using rounded values
    df_previous["Change_in_Amount"] = df_previous["amount_2d"] - df_previous["current_2d"]

    # -------------------------------------------------------
    # Filter non-zero rows (2 decimal precision)
    # -------------------------------------------------------
    non_zero_rows = df_previous[df_previous["Change_in_Amount"].round(2) != 0]
    non_zero_count = len(non_zero_rows)

    # -------------------------------------------------------
    # Save non-zero rows to Excel
    # -------------------------------------------------------
    output_excel = os.path.join(save_dir, f"{previous_file_name}_non_zero.xlsx")
    with pd.ExcelWriter(output_excel, engine="openpyxl") as writer:
        non_zero_rows.to_excel(writer, sheet_name=previous_file_name, index=False)

    return output_excel, non_zero_rows, non_zero_count
