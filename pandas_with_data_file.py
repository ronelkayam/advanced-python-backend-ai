from pathlib import Path
import pandas as pd


def get_project_path(data_subdir: str = ".", output_subdir: str = "outputs") -> tuple[Path, Path]:
    base_dir = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
    data_dir = (base_dir / data_subdir).resolve()
    out_dir = (base_dir / output_subdir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    return data_dir, out_dir


def load_and_clean_sales_data(excel_path: Path) -> pd.DataFrame:
    xls = pd.ExcelFile(excel_path)
    tx = pd.read_excel(xls, sheet_name="Transactions")
    regions = pd.read_excel(xls, sheet_name="Regions")
    products = pd.read_excel(xls, sheet_name="Products")

    tx = tx.drop_duplicates().copy()
    tx["sales_rep"] = tx["sales_rep"].str.strip().str.title()
    tx["coupon_rate"] = tx["coupon_rate"].fillna(0.0)

    # תיקון מיקום הסוגריים ב-fillna + map
    price_lookup = tx.dropna(subset=["unit_price"]).groupby("product")["unit_price"].first()
    tx["unit_price"] = tx["unit_price"].fillna(tx["product"].map(price_lookup))

    tx = tx[tx["qty"] > 0].copy()
    q1, q3 = tx["qty"].quantile(0.25), tx["qty"].quantile(0.75)
    upper_limit = q3 + 1.5 * (q3 - q1)
    tx = tx[tx["qty"] <= upper_limit].copy()

    df = tx.merge(regions, on="region", how="left").merge(products, on="product", how="left")
    df["tx_date"] = pd.to_datetime(df["tx_date"])
    df["gross_revenue"] = df["unit_price"] * df["qty"]
    # תיקון: net_revenue (ולא new_revenue) + הוספת חישוב gross_profit
    df["net_revenue"] = df["gross_revenue"] * (1 - df["coupon_rate"])
    df["gross_profit"] = df["net_revenue"] - (df["unit_cost"] * df["qty"])
    df["month"] = df["tx_date"].dt.to_period("M").astype(str)
    return df


def build_summary_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    by_region = (
        df.groupby(["region", "warehouse", "regional_manager"], as_index=False)
        .agg(
            transactions=("tx_id", "count"),
            unit_sold=("qty", "sum"),
            net_revenue=("net_revenue", "sum"),
            gross_profit=("gross_profit", "sum"),
        )
        .sort_values(by="gross_profit", ascending=False)
    )

    by_month = (
        df.groupby("month", as_index=False)
        .agg(
            net_revenue=("net_revenue", "sum"),
            gross_profit=("gross_profit", "sum"),
        )
        .sort_values(by="month")
    )

    return {
        "by_region": by_region,
        "by_month": by_month,
    }


def export_data(
    clean_df: pd.DataFrame,
    summaries: dict[str, pd.DataFrame],
    out_dir: Path,
) -> dict[str, Path]:
    csv_path = out_dir / "clean_transaction.csv"
    json_path = out_dir / "summary_by_region.json"
    excel_path = out_dir / "export_demo_report.xlsx"

    clean_df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    summaries["by_region"].to_json(json_path, orient="records", indent=2, force_ascii=False)

    export_cols = [
        "tx_id", "tx_date", "month", "region", "warehouse", "sales_rep",
        "product", "category", "qty", "net_revenue", "gross_profit",
    ]
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        summaries["by_region"].to_excel(writer, sheet_name="By_Region", index=False)
        summaries["by_month"].to_excel(writer, sheet_name="By_Month", index=False)
        clean_df[export_cols].head(200).to_excel(writer, sheet_name="Sample_200_rows", index=False)

    return {
        "csv": csv_path,
        "json": json_path,
        "excel": excel_path,
    }


def verify_roundtrip_reads(paths: dict[str, Path]) -> None:
    from_csv = pd.read_csv(paths["csv"], parse_dates=["tx_date"])
    print(f"Read from CSV file -> rows: {len(from_csv)} | tx_date type: {from_csv['tx_date'].dtype}")

    from_json = pd.read_json(paths["json"])
    print(f"Read from JSON -> rows: {len(from_json)} | columns: {from_json.columns.tolist()}")

    xls_out = pd.ExcelFile(paths["excel"])
    from_excel = pd.read_excel(xls_out, sheet_name="By_Region")
    print(f"Read from excel sheets: {xls_out.sheet_names} | rows in By_Region sheet: {len(from_excel)}")
    print(from_excel.round(2))


if __name__ == "__main__":
    data_dir, out_dir = get_project_path(data_subdir=".", output_subdir="outputs")
    source_file = data_dir / "store_operations_dataset.xlsx"

    clean_df = load_and_clean_sales_data(source_file)
    summaries = build_summary_tables(clean_df)
    exported_paths = export_data(clean_df, summaries, out_dir)
    verify_roundtrip_reads(exported_paths)