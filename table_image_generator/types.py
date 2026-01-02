from typing import TypeAlias, TypedDict


Color: TypeAlias = str | tuple[int, int, int]


# フォント情報を格納する辞書
class FontDict(TypedDict):
	file: str | None
	size: int | None
	color: Color | None
	bold: bool | None


# 解決されたフォント情報を格納する辞書
class ResolvedFontDict(TypedDict):
	file: str
	size: int
	color: Color
	bold: bool


# セル情報を格納する辞書
class CellDict(TypedDict):
	value: str
	background: Color | None
	font: FontDict | int | None


# 線の情報を格納する辞書
class BorderDict(TypedDict):
	color: Color | None
	width: int | None


# 解決された線の情報を格納する辞書
class ResolvedBorderDict(TypedDict):
	color: Color
	width: int


# テーブル情報を格納する辞書
class TableData(TypedDict):
	data: list[list[CellDict | str]] | list[list[CellDict]] | list[list[str]]
	background: Color | None
	font: FontDict
	border: BorderDict | int | None


__all__ = [
	"Color",
	"FontDict",
	"CellDict",
	"BorderDict",
	"TableData",
]
