"""Print the newest items of an RSS file."""

import sys
import xml.etree.ElementTree as ET


def newest(path, count=5):
    items = ET.parse(path).getroot().iter("item")
    return [i.findtext("title") for i in items][:count]


if __name__ == "__main__":
    print("\n".join(newest(sys.argv[1])))
