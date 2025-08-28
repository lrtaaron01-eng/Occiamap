# Seed initial data for Occitanie (focus Gard / Alès)
from sqlalchemy.orm import Session
from sqlalchemy import select
from .database import engine, SessionLocal, Base
from . import models

def seed():
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        # Avoid reseed if data exists
        has_prod = db.execute(select(models.Producer).limit(1)).first()
        if has_prod:
            print("Seed already present. Skipping.")
            return

                # Producers (élargis Gard)
        p1 = models.Producer(name="Mas des Cévennes", description="Maraîchage bio en bordure d'Alès.", city="Alès", department="Gard", phone="06 00 00 00 01", email="contact@mas-cevennes.fr")
        p2 = models.Producer(name="Ferme du Gardon", description="Fromages de chèvre fermiers.", city="Anduze", department="Gard", phone="06 00 00 00 02", email="fromages@ferme-gardon.fr")
        pN = models.Producer(name="Les Vergers de Nîmes", description="Fruits de saison et jus.", city="Nîmes", department="Gard", phone="06 00 00 00 05", email="nimes@vergers.fr")
        pU = models.Producer(name="Domaine d'Uzès", description="Huile d'olive et amandes.", city="Uzès", department="Gard", phone="06 00 00 00 06", email="contact@uzesdomaine.fr")
        pB = models.Producer(name="Bagnols Légumes", description="Panier hebdo et aromatiques.", city="Bagnols-sur-Cèze", department="Gard", phone="06 00 00 00 07", email="hello@bagnols-legumes.fr")
        pS = models.Producer(name="Sommières Fermier", description="Œufs plein air et pâtes fraîches.", city="Sommières", department="Gard", phone="06 00 00 00 08", email="contact@sommieres-fermier.fr")
        pV = models.Producer(name="Le Vigan Bio", description="Légumes de montagne et miel.", city="Le Vigan", department="Gard", phone="06 00 00 00 09", email="levigan@bio.fr")
        # hors Gard (exemples Occitanie)
        p3 = models.Producer(name="Domaine Hérault Vert", description="Fruits et huiles d'olive.", city="Montpellier", department="Hérault", phone="06 00 00 00 03", email="contact@herault-vert.fr")
        p4 = models.Producer(name="Toulouse Fermier", description="Produits fermiers variés.", city="Toulouse", department="Haute-Garonne", phone="06 00 00 00 04", email="hello@tlse-fermier.fr")
        db.add_all([p1, p2, pN, pU, pB, pS, pV, p3, p4])
        db.flush()

        # Pickup points (sites disponibles) — Gard prioritaire
        pp1 = models.PickupPoint(name="Place des Martyrs", address="Pl. des Martyrs, 30100 Alès", city="Alès", department="Gard", weekday=3, start_time="17:00", end_time="19:00", details="Sous le kiosque.")
        pp2 = models.PickupPoint(name="Marché d'Anduze", address="Centre, 30140 Anduze", city="Anduze", department="Gard", weekday=5, start_time="09:00", end_time="12:00", details="Près de l'entrée principale.")
        ppN1 = models.PickupPoint(name="Les Halles", address="Rue Général Perrier, 30000 Nîmes", city="Nîmes", department="Gard", weekday=6, start_time="10:00", end_time="12:30", details="Devant l'entrée principale.")
        ppN2 = models.PickupPoint(name="Jardins de la Fontaine", address="Quai de la Fontaine, 30000 Nîmes", city="Nîmes", department="Gard", weekday=2, start_time="17:30", end_time="19:00", details="Entrée principale côté quai.")
        ppU1 = models.PickupPoint(name="Place aux Herbes", address="Place aux Herbes, 30700 Uzès", city="Uzès", department="Gard", weekday=6, start_time="09:30", end_time="12:30", details="Côté cathédrale.")
        ppB1 = models.PickupPoint(name="Place Mallet", address="Place Mallet, 30200 Bagnols-sur-Cèze", city="Bagnols-sur-Cèze", department="Gard", weekday=4, start_time="17:00", end_time="19:00", details="Près du théâtre.")
        ppS1 = models.PickupPoint(name="Place Jean Jaurès", address="Pl. Jean Jaurès, 30250 Sommières", city="Sommières", department="Gard", weekday=5, start_time="10:00", end_time="12:00", details="Sous les platanes.")
        ppV1 = models.PickupPoint(name="Halle du Marché", address="Centre-ville, 30120 Le Vigan", city="Le Vigan", department="Gard", weekday=6, start_time="08:30", end_time="11:30", details="Allée centrale.")
        # autres départements
        pp3 = models.PickupPoint(name="Esplanade de Montpellier", address="Esplanade, 34000 Montpellier", city="Montpellier", department="Hérault", weekday=2, start_time="18:00", end_time="20:00", details="Côté Jardin du Peyrou.")
        pp4 = models.PickupPoint(name="Capitole", address="Place du Capitole", city="Toulouse", department="Haute-Garonne", weekday=4, start_time="17:30", end_time="19:30", details="À côté de la fontaine.")
        db.add_all([pp1, pp2, ppN1, ppN2, ppU1, ppB1, ppS1, ppV1, pp3, pp4])

        # Products (focus Gard)
        prods = [
            models.Product(producer_id=p1.id, name="Panier légumes", description="Panier hebdo 4-5 kg de saison", category="Légumes", unit="panier", price=15.0, stock=30, is_available=True, city="Alès", department="Gard"),
            models.Product(producer_id=p1.id, name="Courgettes", description="Courgettes bio", category="Légumes", unit="kg", price=3.2, stock=50, is_available=True, city="Alès", department="Gard"),
            models.Product(producer_id=p2.id, name="Fromage de chèvre frais", description="Frais 150g", category="Fromages", unit="pièce", price=3.8, stock=80, is_available=True, city="Anduze", department="Gard"),
            models.Product(producer_id=pN.id, name="Pommes de Nîmes", description="Variétés locales", category="Fruits", unit="kg", price=2.8, stock=100, is_available=True, city="Nîmes", department="Gard"),
            models.Product(producer_id=pN.id, name="Jus de pomme", description="Bouteille 1L", category="Boissons", unit="bouteille", price=3.9, stock=60, is_available=True, city="Nîmes", department="Gard"),
            models.Product(producer_id=pU.id, name="Huile d'olive d'Uzès", description="Bouteille 75cl", category="Huiles", unit="bouteille", price=13.5, stock=40, is_available=True, city="Uzès", department="Gard"),
            models.Product(producer_id=pB.id, name="Panier Bagnols", description="Sélection hebdo", category="Légumes", unit="panier", price=14.0, stock=25, is_available=True, city="Bagnols-sur-Cèze", department="Gard"),
            models.Product(producer_id=pS.id, name="Œufs plein air", description="Boîte de 12", category="Œufs", unit="boîte", price=4.3, stock=100, is_available=True, city="Sommières", department="Gard"),
            models.Product(producer_id=pV.id, name="Miel de montagne", description="Pot 500g", category="Miel", unit="pot", price=7.5, stock=40, is_available=True, city="Le Vigan", department="Gard"),
            # autres départements (exemples)
            models.Product(producer_id=p3.id, name="Huile d'olive Hérault", description="Bouteille 75cl", category="Huiles", unit="bouteille", price=12.5, stock=40, is_available=True, city="Montpellier", department="Hérault"),
            models.Product(producer_id=p4.id, name="Œufs plein air", description="Boîte de 12", category="Œufs", unit="boîte", price=4.2, stock=100, is_available=True, city="Toulouse", department="Haute-Garonne"),
        ]
        db.add_all(prods)

        db.commit()
        print("Seed completed.")
    finally:
        db.close()

if __name__ == "__main__":
    seed()
