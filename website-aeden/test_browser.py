"""Exercise the actual generated site in Chromium before deployment."""
import subprocess, sys, time, re, json
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent/"dist"
server=subprocess.Popen([sys.executable,"-m","http.server","8765","--bind","127.0.0.1","--directory",str(root)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    time.sleep(0.7)
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={"width":1440,"height":950})
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto("http://127.0.0.1:8765/")
        page.get_by_role("heading",name="Aedan Blackwell",exact=True).wait_for()
        page.locator(".systempanel .meterbox").first.wait_for()
        assert page.locator(".modulecard").count()==7
        assert page.locator("#nav details").count()==0
        assert "ENCYCLOPÉDIE" not in page.locator("#nav").inner_text()
        assert page.locator(".latest-banner").count()==1
        assert page.locator(".systempanel .meter.EP").count()==1
        ep=json.loads((root/"index.json").read_text(encoding="utf-8"))["status"]["ressources"]["EP"]
        assert page.locator(".meter.EP.unknown").count()==int(ep["actuelle"] is None)
        for route,heading in [("characters","Personnages et relations"),("inventory","Inventaire et finances"),("arche","Arche Industries"),("beasts","Bestiaire d’Elyndra"),("journal","Journal des aventures"),("world","Atlas d’Elyndra"),("gallery","Galerie des illustrations"),("favorites","Mes favoris")]:
            page.locator(f'#nav a[href="#{route}"]').click()
            page.get_by_role("heading",name=heading,exact=True).first.wait_for()
            assert page.locator("#content").inner_text().strip()
        page.locator('#nav a[href="#characters"]').click()
        page.get_by_role("heading",name="Personnages et relations",exact=True).wait_for()
        page.get_by_role("button",name="Famille",exact=True).click()
        assert page.locator(".codex-entry").count()>=1
        page.get_by_role("button",name="Tous",exact=True).click()
        page.get_by_role("searchbox",name="Rechercher un personnage").fill("Eryan")
        page.locator(".codex-entry").filter(has_text="Eryan Valeris").click()
        page.locator(".codex-detail .codex-article h1").wait_for()
        assert "Eryan Valeris" in page.locator(".codex-detail .codex-article h1").inner_text()
        page.get_by_role("button",name="Ajouter aux favoris",exact=False).click()
        page.locator('#nav a[href="#favorites"]').click()
        page.get_by_role("heading",name="Mes favoris",exact=True).wait_for()
        page.locator("#content .tile").first.wait_for()
        assert page.locator("#content .tile").count()>=1
        page.locator("#search").fill("Kharvoss")
        page.get_by_role("heading",name="Recherche",exact=True).wait_for()
        page.locator("#content .tile").first.wait_for()
        assert page.locator("#content .tile").count()>0
        page.locator("#search").fill("")
        page.locator('#nav a[href="#gallery"]').click()
        page.get_by_role("heading",name="Galerie des illustrations",exact=True).wait_for()
        page.locator(".gallery button").first.click()
        page.locator("#zoom").wait_for(state="visible")
        assert page.locator("#zoom").is_visible()
        page.keyboard.press("Escape")
        page.locator("#zoom").wait_for(state="hidden")
        page.locator('#nav a[href="#inventory"]').click()
        page.get_by_role("heading",name="Inventaire et finances",exact=True).wait_for()
        page.locator(".inventory-terminal .codex-entry").first.wait_for()
        page.get_by_role("button",name="Équipement",exact=True).click()
        page.get_by_role("searchbox",name="Rechercher un objet").fill("Vesperyx")
        page.locator(".inventory-terminal .codex-entry").filter(has_text="Vesperyx").click()
        page.locator(".inventory-terminal-article h1").wait_for()
        page.get_by_role("searchbox",name="Rechercher un objet").fill("")
        page.get_by_role("button",name="Stockage",exact=True).click()
        page.locator(".inventory-terminal .codex-entry").filter(has_text="Bracelet dimensionnel").click()
        assert page.locator(".inventory-terminal .meter.unknown").count()==1
        page.get_by_role("button",name="Consommables",exact=True).click()
        assert page.locator(".inventory-terminal .codex-entry").count()>0
        page.get_by_role("button",name="Biens d’Arche",exact=True).click()
        page.locator(".inventory-terminal .codex-entry").filter(has_text="Résidence Nomade").click()
        assert "Arche Industries" in page.locator(".inventory-terminal .terminal-info").inner_text()
        page.locator('#nav a[href="#beasts"]').click()
        page.get_by_role("heading",name="Bestiaire d’Elyndra",exact=True).wait_for()
        page.get_by_role("button",name="Monstres",exact=True).last.click()
        page.locator(".terminal-shell .codex-entry").first.wait_for()
        assert "Monstre" in page.locator(".terminal-shell .codex-entry").first.inner_text()
        page.get_by_role("button",name="Référentiel Fondateur · spoilers").click()
        page.locator(".terminal-shell .codex-entry").first.wait_for()
        page.get_by_role("searchbox",name="Rechercher une espèce").fill("Loup des brumes")
        page.locator(".terminal-shell .codex-entry").filter(has_text="Loup des brumes").click()
        assert page.locator(".terminal-stats .stat").count()>=6
        page.locator('#nav a[href="#arche"]').click()
        page.get_by_role("heading",name="Arche Industries",exact=True).wait_for()
        page.get_by_role("button",name="Contrat de création",exact=True).click()
        page.locator(".official-record .enterprise-article h1").first.wait_for()
        assert page.locator(".ownership-bar").count()==1
        page.get_by_role("button",name="Finances",exact=True).click()
        assert page.locator(".transaction-list").count()==1
        page.get_by_role("button",name="Divisions",exact=True).click()
        assert page.locator(".division-card").count()>=5
        page.locator('#nav a[href="#home"]').click()
        page.get_by_role("heading",name="Aedan Blackwell",exact=True).wait_for()
        page.screenshot(path="website-aeden/dashboard-v2.png",full_page=True)
        mobile=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
        mobile.on("pageerror",lambda e:errors.append(str(e)))
        mobile.goto("http://127.0.0.1:8765/")
        mobile.get_by_role("heading",name="Aedan Blackwell",exact=True).wait_for()
        mobile.locator("#menu").click()
        mobile.locator('#nav a[href="#inventory"]').click()
        mobile.get_by_role("heading",name="Inventaire et finances",exact=True).wait_for()
        assert not errors,errors
        browser.close()
    print("Desktop/mobile browser navigation, search, filters, favorites and zoom passed")
finally:
    server.terminate()
    server.wait(timeout=10)
