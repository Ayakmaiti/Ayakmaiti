<div align="center">
  <img src="profile/cards/01-header.svg" width="100%" alt="En-tête animé présentant Aya Kmaiti, étudiante en Data Science et Intelligence Artificielle, ses compétences et ses statistiques GitHub" />
  <br />
  <img src="https://komarev.com/ghpvc/?username=Ayakmaiti&color=FF8A3D&style=flat-square" alt="Nombre de visites du profil GitHub d’Aya Kmaiti" />
  <br />
  <img src="profile/cards/02-about.svg" width="100%" alt="Présentation d'Aya sous forme de conversation en français" />
  <br />
  <img src="profile/cards/03-stack.svg" width="100%" alt="Stack technique animée : intelligence artificielle, données, cloud, DevOps et développement" />
  <br />
  <a href="https://github.com/Ayakmaiti"><img src="profile/cards/04a-stats.svg" width="49%" alt="Statistiques GitHub : commits, pull requests, issues, étoiles et dépôts" /></a>
  <img src="profile/cards/04b-languages.svg" width="49%" alt="Répartition des langages de programmation utilisés dans les dépôts GitHub" />
  <br />
  <img src="profile/cards/05-streak.svg" width="100%" alt="Série de contributions GitHub : total, série actuelle et plus longue série" />
  <br />
  <img src="profile/cards/06-contributions.svg" width="100%" alt="Calendrier annuel des contributions GitHub en grille thermique" />
  <br />
  <img src="profile/cards/07-activity.svg" width="100%" alt="Évolution de l'activité de contribution sur les soixante derniers jours" />
  <br />
  <img src="profile/cards/08-trophies.svg" width="100%" alt="Trophées GitHub classés selon les commits, étoiles, pull requests, dépôts, abonnés, issues et ancienneté" />
  <br />
  <img src="profile/cards/09-achievements.svg" width="100%" alt="Succès GitHub obtenus ou objectifs de badges à débloquer" />
  <br />
  <img src="profile/cards/10-domains.svg" width="100%" alt="Domaines d'expertise : IA et MLOps, Cloud et DevOps, back-end et front-end" />
  <br />
  <img src="profile/cards/11-projects.svg" width="100%" alt="Quatre projets épinglés : API Iris, StudyMate AI, E-Bank et Spring MVC" />
  <br />
  <img src="profile/cards/12-links.svg" width="100%" alt="Liens vers GitHub, LinkedIn et les moyens de contact d'Aya Kmaiti" />
</div>

---

### Configuration avant publication

Modifier les champs `PROFILE_INFO` au début de `profile/render.py` :

- `school_years` : années exactes du cursus ;
- `email` et `linkedin` : coordonnées réelles ;
- `looking` : domaine et date de disponibilité ;
- `preferred_tool` : outil favori et courte phrase personnelle ;
- `kaggle`, `huggingface`, `dockerhub`, `portfolio` : liens facultatifs (laisser vides pour les masquer).

La quatrième carte projet est provisoirement `Spring-MVC-avec-Thymeleaf`. Elle pourra être remplacée par AWS/Zabbix ou Kubernetes lorsque le dépôt correspondant contiendra les fichiers du projet et une description validée.

### Génération locale

```bash
python -m pip install fonttools pillow
GITHUB_TOKEN="<votre-token>" python profile/render.py
```

Pour une génération sans animations SMIL :

```bash
STATIC=1 python profile/render.py
```

Les statistiques de contributions nécessitent un token GitHub. Sans token ou si l'API est indisponible, les cartes utilisent des données d'exemple explicitement marquées ; elles ne sont pas présentées comme des statistiques réelles.

### GitHub Actions

Le workflow `profile-cards.yml` actualise les cartes chaque jour, à la demande et lors des changements sous `profile/`. Dans **Settings → Actions → General → Workflow permissions**, sélectionner **Read and write permissions**.

Secrets :

- `PROFILE_TOKEN` (facultatif, recommandé) : PAT personnel avec la permission `read:user`, utilisé en priorité pour les contributions privées ;
- aucun secret obligatoire : `GITHUB_TOKEN` est fourni automatiquement par Actions et couvre les données publiques accessibles au workflow.

Les images sont des SVG autonomes : aucun JavaScript n'est utilisé. Les animations CSS/SMIL respectent `prefers-reduced-motion`. Les cartes sont contrôlées pour être du XML SVG valide avant écriture.
