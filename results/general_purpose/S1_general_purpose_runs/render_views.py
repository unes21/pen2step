"""Render a STEP solid as four hidden-line drawings (front, top, right side, isometric) in one PNG. No ground truth is used."""
import io, sys
import cadquery as cq
from cadquery.occ_impl.exporters.svg import getSVG
import cairosvg
from PIL import Image, ImageDraw
O, X, Z, D = (0, 0, 0), (1, 0, 0), (0, 0, 1), (1, 1, 1)
# each view rotates the solid so that view-right = +X, view-up = +Y, viewer on +Z (Z-up model, front seen from -Y)
VIEWS = [("FRONT (X right, Z up)", lambda s: s.rotate(O, X, -90)), ("TOP (X right, Y up)", lambda s: s),
         ("RIGHT SIDE (Y right, Z up)", lambda s: s.rotate(O, D, -120)),
         ("ISOMETRIC (front, right, top faces)", lambda s: s.rotate(O, Z, -45).rotate(O, X, -54.74))]
def render(step, png, cell=520):
    shp = cq.importers.importStep(step).val(); bb = shp.BoundingBox()
    sheet = Image.new("RGB", (2 * cell, 2 * cell + 40), "white"); d = ImageDraw.Draw(sheet)
    for k, (name, tf) in enumerate(VIEWS):
        svg = getSVG(tf(shp), {"width": cell, "height": cell - 40, "marginLeft": 30, "marginTop": 30, "showAxes": False,
                           "projectionDir": (0, 0, 1), "strokeWidth": -1, "strokeColor": (0, 0, 0), "hiddenColor": (150, 150, 150), "showHidden": True})
        im = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), background_color="white"))).convert("RGB")
        x, y = (k % 2) * cell, 40 + (k // 2) * cell
        sheet.paste(im, (x, y + 30)); d.text((x + 12, y + 8), name, fill="black")
    d.text((12, 12), f"Rendered solid; bounding box {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} (X x Y x Z, model units); grey lines are hidden edges", fill="black")
    sheet.save(png)
if __name__ == '__main__': render(sys.argv[1], sys.argv[2])
