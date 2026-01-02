import json
import os
from typing import Any
from pathlib import Path

from .types import BorderDict, CellDict, Color, FontDict, TableData


# インポートエラー
class ImportError(Exception): pass


# 色情報を検証
def __validate_color(value: Any, exception: Exception = ImportError("Invalid color format")) -> Color:
	if isinstance(value, str):
		if value.startswith("#") and len(value) == 7:
			try:
				int(value[1:], 16)
			except ValueError:
				raise exception
			return value
		
		raise exception
	
	if isinstance(value, tuple):
		if len(value) != 3:
			raise exception
		if not (isinstance(value[0], int) and isinstance(value[1], int) and isinstance(value[2], int)):
			raise exception
		return value
	
	raise exception

# フォント情報を検証
def __validate_font(
	value: Any,
	exception: Exception = ImportError("Invalid font format"),
) -> FontDict:
	if not isinstance(value, dict):
		raise exception
	
	# フォントファイルの指定
	file = value.get("file", None)
	if file is not None:
		if not isinstance(file, str):
			raise exception
		if not os.path.isfile(file):
			raise FileNotFoundError(f'Font file not found: "{file}"')
	else:
		file = None
	
	# フォントサイズの指定
	size = value.get("size", None)
	if size is not None:
		if not isinstance(size, int):
			raise exception
		if size <= 0:
			raise exception
	else:
		size = None
	
	# フォント色の指定
	color = value.get("color", None)
	if color is not None:
		color = __validate_color(color, exception)
	else:
		color = None
	
	# フォント太字の指定
	bold = value.get("bold", None)
	if bold is not None:
		if not isinstance(bold, bool):
			raise exception
	else:
		bold = None
	
	# フォント情報を格納する辞書を返す
	font_dict: FontDict = {
		"file": file,
		"size": size,
		"color": color,
		"bold": bold,
	}
	return font_dict

# 線の情報を検証
def __validate_border(value: Any, exception: Exception = ImportError("Invalid border format")) -> BorderDict:
	if not isinstance(value, dict):
		raise exception
	
	color = value.get("color", None)
	if color is not None:
		color = __validate_color(color, exception)
	else:
		color = None
	
	width = value.get("width", None)
	if width is not None:
		if not isinstance(width, int):
			raise exception
		if width <= 0:
			raise exception
	else:
		width = None
	
	border_dict: BorderDict = {
		"color": color,
		"width": width,
	}
	return border_dict

# テーブルデータのセルデータを検証
def __validate_cell_data(value: Any) -> CellDict | str:
	# セルデータが文字列であるか検証
	if isinstance(value, str):
		return value
	
	# セルデータが辞書であるか検証
	if not isinstance(value, dict): raise ImportError("'data' value is not a string or dictionary")
	
	# セルの値の指定
	if "value" not in value: raise ImportError("'value' key not found")
	if not isinstance(value["value"], str): raise ImportError("'value' value is not a string")
	v: str = value["value"]
	
	# 背景色の指定
	background = value.get("background", None)
	if background is not None:
		background = __validate_color(background, ImportError("'background' value is not a color format"))
	else:
		background = None
	
	# フォントの指定
	font = value.get("font", None)
	if font is not None:
		font = __validate_font(font, ImportError("'font' value is not a font format"))
	
	# セルデータを格納する辞書を返す
	cell_dict: CellDict = {
		"value": v,
		"background": background,
		"font": font,
	}
	return cell_dict

# テーブルデータを検証
def __validate_table_data(value: Any) -> list[list[CellDict | str]] | list[list[CellDict]] | list[list[str]]:
	rows: list[list[CellDict | str]] = []
	col_count: int | None = None
	
	if not isinstance(value, list): raise ImportError("'data' value is not a list")
	for row in value:
		if not isinstance(row, list): raise ImportError("'data' value is not a list")
		for cell in row:
			__validate_cell_data(cell)
			
			if col_count is None:
				col_count = len(row)
			elif col_count != len(row):
				raise ImportError("'data' value is not a rectangular table")
		rows.append(row)
	
	return rows


# テーブルデータをインポート
def import_table_data(file: str | Path, encoding: str = "utf-8") -> TableData:
	with open(file, "r", encoding=encoding) as fp:
		json_data = json.load(fp)
	
	# テーブルデータが辞書であるか検証
	if not isinstance(json_data, dict): raise ImportError("not a dictionary")
	
	# 背景色の検証
	background = json_data.get("background", None)
	if background is not None:
		background = __validate_color(background, ImportError("'background' value is not a color format"))
	else:
		background = None
	
	# フォントの検証
	font = __validate_font(
		json_data.get("font", {}),
		ImportError("'font' value is not a font format"),
	)
	
	# 線の設定
	border = json_data.get("border", None)
	if border is not None:
		border = __validate_border(border, ImportError("'border' value is not a border format"))
	else:
		border = None
	
	# テーブルデータの検証
	if "data" not in json_data: raise ImportError("'data' key not found")
	data = __validate_table_data(json_data["data"])
	
	
	table_data: TableData = {
		"data": data,
		"background": background,
		"font": font,
		"border": border,
	}
	return table_data


__all__ = ["ImportError", "import_table_data"]
