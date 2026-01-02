import math

from PIL import Image, ImageFont, ImageDraw

from .types import Color, ResolvedBorderDict, ResolvedFontDict, TableData


class Generator:
	def __init__(self):
		self.__fonts: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}
		self.__colors: dict[str, tuple[int, int, int]] = {}
	
	# 色を取得
	def __load_color(self, color: Color) -> tuple[int, int, int]:
		if isinstance(color, tuple): return color
		if isinstance(color, str):
			if color in self.__colors:
				return self.__colors[color]
		
		if not color.startswith("#"):
			raise ValueError(f"Invalid color format: {color}")
		
		try:
			r = int(color[1:3], 16)
			g = int(color[3:5], 16)
			b = int(color[5:7], 16)
			return (r, g, b)
		except ValueError:
			raise ValueError(f"Invalid color format: {color}")
	
	# フォントを取得
	def __load_font(self, file: str, size: int) -> ImageFont.FreeTypeFont:
		if (file, size) in self.__fonts:
			return self.__fonts[(file, size)]
		
		font = ImageFont.truetype(file, size)
		self.__fonts[(file, size)] = font
		return font
	
	# 太字の幅を取得
	def __stroke_width(self, bold: bool) -> float:
		return 1 if bold else 0
	
	# テーブルを生成
	def generate(self, data: TableData) -> Image.Image:
		default_font: ResolvedFontDict = {
			"file": data["font"]["file"] or "C:\\Windows\\Fonts\\meiryo.ttc",
			"size": data["font"]["size"] or 16,
			"color": data["font"]["color"] or (0, 0, 0),
			"bold": data["font"]["bold"] or False,
		}
		default_background: Color = data["background"] or (255, 255, 255)
		if isinstance(data["border"], dict):
			border: ResolvedBorderDict = {
				"color": data["border"]["color"] or (0, 0, 0),
				"width": data["border"]["width"] or 1,
			}
		else:
			border: ResolvedBorderDict = {
				"color": (0, 0, 0),
				"width": data["border"] if isinstance(data["border"], int) else 1,
			}
		
		# テーブルの描画情報を取得
		table: list[list[tuple[str, ImageFont.FreeTypeFont, tuple[int, int, int], bool, tuple[int, int, int]]]] = []
		for row in data["data"]:
			row_cells: list[tuple[str, ImageFont.FreeTypeFont, tuple[int, int, int], bool, tuple[int, int, int]]] = []
			for cell in row:
				if isinstance(cell, str):
					value = cell
					font = self.__load_font(default_font["file"], default_font["size"])
					color = self.__load_color(default_font["color"])
					bold = default_font["bold"]
					bg = self.__load_color(default_background)
				else:
					value = cell["value"]
					font = self.__load_font(default_font["file"], default_font["size"])
					color = self.__load_color(default_font["color"])
					bold = default_font["bold"]
					if "font" in cell:
						if isinstance(cell["font"], dict):
							font = self.__load_font(cell["font"].get("file", None) or default_font["file"], cell["font"].get("size", None) or default_font["size"])
							color = self.__load_color(cell["font"].get("color", None) or default_font["color"])
							bold = cell["font"].get("bold", None) or default_font["bold"]
						elif isinstance(cell["font"], int):
							font = self.__load_font(default_font["file"], cell["font"])
					bg = self.__load_color(cell["background"] or default_background)
				
				row_cells.append((value, font, color, bold, bg))
			
			table.append(row_cells)
		
		# 各セルのサイズを取得
		cells_size: list[list[tuple[int, int]]] = []
		for row in table:
			cells_size_row: list[tuple[int, int]] = []
			for cell in row:
				text, font, color, bold, bg = cell
				bbox = font.getbbox(text, stroke_width=self.__stroke_width(bold))
				w = bbox[2] - bbox[0]
				h = bbox[3] - bbox[1]
				
				cells_size_row.append((math.ceil(w), math.ceil(h)))
			cells_size.append(cells_size_row)
		
		# 各列と行のサイズを取得
		def define_table_size(cells_size: list[list[tuple[int, int]]]) -> tuple[list[int], list[int]]:
			cols: int = len(cells_size[0])
			rows: int = len(cells_size)
			cols_size: dict[int, list[int]] = {}
			rows_size: dict[int, list[int]] = {}
			for r in range(0, len(cells_size), 1):
				for c in range(0, len(cells_size[r]), 1):
					w, h = cells_size[r][c]
					
					if c not in cols_size: cols_size[c] = []
					cols_size[c].append(w)
					
					if r not in rows_size: rows_size[r] = []
					rows_size[r].append(h)
			
			return (
				[max(cols_size[c]) + default_font["size"] for c in range(0, cols, 1)],
				[max(rows_size[r]) + default_font["size"] for r in range(0, rows, 1)],
			)
		cols_size, rows_size = define_table_size(cells_size)
		
		# 画像生成の準備
		cols = len(cols_size)
		rows = len(rows_size)
		width = sum(cols_size) + border["width"] * (cols + 1)
		height = sum(rows_size) + border["width"] * (rows + 1)
		image = Image.new("RGB", (width, height), border["color"])
		draw = ImageDraw.Draw(image)
		
		# テーブルの描画
		for r in range(0, rows, 1):
			for c in range(0, cols, 1):
				text, font, color, bold, bg = table[r][c]
				bx = sum(cols_size[:c]) + border["width"] * (c + 1)
				by = sum(rows_size[:r]) + border["width"] * (r + 1)
				bbox = font.getbbox(text, stroke_width=self.__stroke_width(bold))
				w = bbox[2] - bbox[0]
				h = bbox[3] - bbox[1]
				x = bx + math.ceil((cols_size[c] - w) / 2) - bbox[0]
				y = by + math.ceil((rows_size[r] - h) / 2) - bbox[1]
				draw.rectangle((bx, by, bx + cols_size[c] - 1, by + rows_size[r] - 1), fill=bg)
				draw.text((x, y), text, font=font, fill=color, stroke_width=self.__stroke_width(bold))
		
		return image


__all__ = [
	"Generator",
]
