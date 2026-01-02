import argparse

from table_image_generator.import_data import import_table_data
from table_image_generator.generator import Generator


def main():
	parser = argparse.ArgumentParser()
	parser.add_argument("input", type=str, help="input json file")
	parser.add_argument("output", type=str, help="output image file")
	args = parser.parse_args()
	
	data = import_table_data(args.input)
	
	generator = Generator()
	image = generator.generate(data)
	image.save(args.output)
	
	print(f"Image saved to {args.output}")


if __name__ == "__main__":
	main()
