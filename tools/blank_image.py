from PIL import Image


def blank_image(input_file, output_file):
    img = Image.open(input_file)
    rgba = img.convert('RGBA')
    rgba_data = rgba.getdata()
    new_data = []
    for c in rgba_data:
        new_data.append((150, 200, 255, 255))
    rgba.putdata(new_data)
    rgba.save(output_file)


if __name__ == '__main__':
    blank_image('examples/IMAGE_A.png', 'examples/IMAGE_A_BLANK.png')
    blank_image('examples/IMAGE_B.png', 'examples/IMAGE_B_BLANK.png')
    blank_image('examples/IMAGE_C.png', 'examples/IMAGE_C_BLANK.png')
    blank_image('examples/IMAGE_D.png', 'examples/IMAGE_D_BLANK.png')
