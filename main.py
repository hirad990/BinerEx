from BinerEx import parse, color, font, graphic, __version__

parse(color.green + "salam" + color.reset)

app = graphic.Window("AppTest",theme="light")
button1 = app.button(font.gothic("i am hirad990"))
button1.pack()
label1 = app.label("salam", True)
label1.pack()
app.run()