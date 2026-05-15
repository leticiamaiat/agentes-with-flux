export type SpreadsheetParserInput = {
  filePath: string;
  originalName: string;
};

export type SpreadsheetParserResult = {
  rows: unknown[];
  errors: Array<{
    rowNumber?: number;
    field?: string;
    message: string;
  }>;
};

export async function parseSpreadsheet(
  _input: SpreadsheetParserInput
): Promise<SpreadsheetParserResult> {
  throw new Error("Spreadsheet parser is not implemented in this POC round");
}
