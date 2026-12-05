# 12_website.be - a small website
# Run:  ./be run examples/12_website.be
# Then open http://localhost:8000 in your browser. Stop with Ctrl+C.

dhoro site = website()
dhoro visits = 0

site.pata("/", kaj (r) {
    visits += 1
    ferot "<h1>Assalamu alaikum!</h1>"
        + "<p>This website is written in BE. You are visitor number {visits}.</p>"
        + "<p>Try <a href='/hello/Rina'>/hello/Rina</a> or <a href='/jog?a=2&b=3'>/jog?a=2&b=3</a></p>"
})

# :naam is a part of the path
site.pata("/hello/:naam", kaj (r) {
    ferot "<h1>Hello {r.ongsho["naam"]}!</h1>"
})

# ?a=2&b=3 is the query; a dictionary is sent back as JSON
site.pata("/jog", kaj (r) {
    ferot {"a": r.prosno["a"], "b": r.prosno["b"], "jogfol": r.prosno["a"] + r.prosno["b"]}
})

site.pata("/secret", kaj (r) {
    ferot uttor("Not allowed", 403)
})

site.chalao(8000)
