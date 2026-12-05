import pymupdf as pdf


def frame_matrix(page, pix, dpi):
    scale = pdf.Matrix(dpi / 72, dpi / 72)
    origin = pdf.Matrix(1, 0, 0, 1, -pix.x, -pix.y)
    return page.rotation_matrix * scale * origin


def norm_to_pt(box, pix, matrix):
    x0, y0, x1, y1 = box
    if not (0 <= x0 < x1 <= 1000 and 0 <= y0 < y1 <= 1000):
        raise ValueError("invalid normalized box")
    px = pdf.Rect(x0 * pix.width / 1000, y0 * pix.height / 1000,
                  x1 * pix.width / 1000, y1 * pix.height / 1000)
    return px * ~matrix


def pt_to_norm(box, pix, matrix):
    px = pdf.Rect(box) * matrix
    return (1000 * px.x0 / pix.width, 1000 * px.y0 / pix.height,
            1000 * px.x1 / pix.width, 1000 * px.y1 / pix.height)


def test_text_box():
    cases = [
        (0, None, (80, 240, 320, 360)),
        (90, None, (840, 80, 960, 320)),
        (180, None, (480, 840, 720, 960)),
        (270, None, (240, 480, 360, 720)),
        (90, pdf.Rect(360, 0, 540, 200), (120, 80, 240, 320)),
    ]
    dpi = 144
    box = pdf.Rect(40, 120, 160, 180)
    with pdf.open() as doc:
        page = doc.new_page(width=440, height=660)
        page.set_cropbox(pdf.Rect(20, 30, 420, 630))
        page.draw_rect(box, color=(1, 0, 0), width=2)
        page.insert_text((44, 144), "EPS 2027E", fontsize=12)
        assert box.contains(page.search_for("EPS 2027E")[0])
        for rotation, clip, expected in cases:
            page.set_rotation(rotation)
            pix = page.get_pixmap(dpi=dpi, clip=clip, alpha=False)
            matrix = frame_matrix(page, pix, dpi)
            assert tuple(box * matrix) == expected
            left, top, _, bottom = expected
            red, green, blue = pix.pixel(left, (top + bottom) // 2)
            assert red > 220 and max(green, blue) < 40
            norm = pt_to_norm(box, pix, matrix)
            exact = norm_to_pt(norm, pix, matrix)
            assert max(abs(a - b) for a, b in zip(exact, box)) < 0.001
            rounded = norm_to_pt(tuple(round(v) for v in norm), pix, matrix)
            tolerance = max(pix.width, pix.height) * 0.5 / 1000 * 72 / dpi
            assert max(abs(a - b) for a, b in zip(rounded, box)) <= tolerance + 0.001


if __name__ == "__main__":
    test_text_box()
