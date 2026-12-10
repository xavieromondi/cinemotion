"""Pure image-space framing error; not motor angles."""
def framing_error(box, width, height):
    if width <= 0 or height <= 0:
        raise ValueError("Invalid frame dimensions")
    x,y,w,h = box
    if w <= 0 or h <= 0 or x < 0 or y < 0 or x+w > width or y+h > height:
        raise ValueError("Invalid bounding box")
    return ((x+w/2-width/2)/(width/2), (y+h/2-height/2)/(height/2))
