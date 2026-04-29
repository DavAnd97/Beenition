# ruff: noqa
import pathlib
from string import ascii_letters, digits

import pandas as pd

MAX_ENUM_VALUES = 50


class CSV2Pydantic:
    def __init__(self, file_path: str, encoding: str = "ISO-8859-1", delimiter: str = ",") -> None:
        self.file_path = file_path
        self.encoding = encoding
        self.delimiter = delimiter
        self.data = None
        self.schema = {}
        self.enums = {}
        self.pydantic_code = ""
        self.column_mapping = {}

    def load_csv(self) -> None:
        """Load the CSV file into a pandas DataFrame."""
        try:
            self.data = pd.read_csv(
                self.file_path,
                engine="python",
                encoding=self.encoding,
                sep=self.delimiter,
                on_bad_lines="skip",
            )
        except Exception as e:
            msg = f"Failed to load CSV file: {e}"
            raise ValueError(msg)

    def sanitize_column_name(self, col_name: str) -> str:
        """Sanitize column names to be valid Python identifiers."""
        sanitized_name = (
            col_name.replace(" ", "_")
            .replace("(", "")
            .replace(")", "")
            .replace("/", "_")
            .replace("'", "")
            .replace(".", "")
        )
        if sanitized_name[0].isdigit():
            sanitized_name = "_" + sanitized_name
        return sanitized_name

    def analyze_columns(self) -> None:
        """Analyze columns to determine data types and possible enums."""
        if self.data is None:
            raise ValueError("Data not loaded. Call load_csv() first.")

        for col in self.data.columns:
            sanitized_name = self.sanitize_column_name(col)
            self.column_mapping[sanitized_name] = col
            dtype = self.data[col].dtype

            # Check for enumerations (columns with a limited number of unique values)
            unique_values = self.data[col].dropna().unique()
            if 1 < len(unique_values) <= MAX_ENUM_VALUES:
                enum_name = self.sanitize_column_name(col)
                self.enums[enum_name] = unique_values
                self.schema[sanitized_name] = f"{enum_name} | None"
            elif dtype == "object":
                self.schema[sanitized_name] = "str | None"
            elif "int" in str(dtype):
                self.schema[sanitized_name] = "int | None"
            elif "float" in str(dtype):
                self.schema[sanitized_name] = "float | None"
            else:
                self.schema[sanitized_name] = "str | None"  # Default to string if unsure

    def generate_pydantic_schema(self) -> str:
        """Generate the Pydantic schema."""
        if not self.schema:
            raise ValueError("Schema not generated. Call analyze_columns() first.")

        self.pydantic_code = (
            "from pydantic import BaseModel\nfrom enum import Enum\nfrom typing import Optional\n"
            "from datetime import datetime\n\n"
        )

        # Add enums
        for enum_name, values in self.enums.items():
            self.pydantic_code += f"class {enum_name}(Enum):\n"
            for value in values:
                safe_value = ""
                for letter in str(value):
                    if letter in ascii_letters + digits:
                        safe_value += letter
                    elif len(safe_value) == 0 or safe_value[-1] != "_":
                        safe_value += "_"
                if safe_value[0].isdigit():
                    safe_value = "_" + safe_value

                # Upper case the value
                safe_value = safe_value.upper()

                self.pydantic_code += f'    {safe_value} = "{value}"\n'
            self.pydantic_code += "\n"

        # Add main Pydantic model
        self.pydantic_code += "class DataModel(BaseModel):\n"
        for col, col_type in self.schema.items():
            self.pydantic_code += f"    {col}: {col_type}\n"

        # Add the parser method
        self.pydantic_code += "\n    @classmethod\n"
        self.pydantic_code += "    def parse_row(cls, row: dict):\n"
        self.pydantic_code += '        """Parse a single row into a DataModel instance."""\n'
        self.pydantic_code += "        mapped_row = {\n"
        for sanitized, original in self.column_mapping.items():
            self.pydantic_code += f'            "{sanitized}": row.get("{original}"),\n'
        self.pydantic_code += "        }\n"
        self.pydantic_code += "        return cls.model_validate(mapped_row)\n"

        return self.pydantic_code

    def save_schema(self, output_path: str) -> str:
        """Save the generated schema to a file."""
        if not self.pydantic_code:
            raise ValueError(
                "Pydantic schema not generated. Call generate_pydantic_schema() first."
            )

        with pathlib.Path(output_path).open("w") as f:
            f.write(self.pydantic_code)
        return output_path


# Example Usage:
if __name__ == "__main__":
    converter = CSV2Pydantic(
        file_path="/Users/asimpoptani/Downloads/5e456d7d6aa59664090456ae01cd5f49daf1c087/2024-09/2024-09-west-yorkshire-stop-and-search.csv"
    )
    converter.load_csv()
    converter.analyze_columns()
    print(converter.generate_pydantic_schema())
# schema_path = converter.save_schema(output_path='pydantic_schema.py')
