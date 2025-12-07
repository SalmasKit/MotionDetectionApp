import streamlit as st
import cv2
import tempfile
import os
import time
from video_processor import FileVideoProcessor, WebcamProcessor

# Configuration de la page
st.set_page_config(
    page_title="Motion Detection",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS moderne et épuré
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%);
    }
    
    h1, h2, h3 {
        color: #ffffff;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.1), rgba(139, 92, 246, 0.1));
        border-radius: 20px;
        margin-bottom: 2rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .metric-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        padding: 1rem;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        text-align: center;
        transition: all 0.3s ease;
        margin-bottom: 0.5rem;
        height: 100%;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        border-color: rgba(99, 102, 241, 0.5);
        box-shadow: 0 10px 30px rgba(99, 102, 241, 0.2);
    }
    
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0.3rem 0;
    }
    
    .metric-label {
        color: #94a3b8;
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .stButton>button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3);
        width: 100%;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 25px rgba(99, 102, 241, 0.5);
    }
    
    .stSelectbox, .stSlider {
        color: white;
    }
    
    .sidebar .sidebar-content {
        background: rgba(15, 23, 42, 0.8);
        backdrop-filter: blur(10px);
    }
    
    .video-container {
        background: rgba(0, 0, 0, 0.3);
        border-radius: 15px;
        padding: 1rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .stImage {
        max-height: 350px;
        object-fit: contain;
    }
    
    .stImage > img {
        max-height: 350px !important;
        width: 100% !important;
        object-fit: contain;
    }
    
    .view-label {
        text-align: center;
        color: #94a3b8;
        font-size: 0.75rem;
        margin-top: 0.5rem;
        font-style: italic;
    }
    
    .status-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.9rem;
    }
    
    .status-success {
        background: rgba(34, 197, 94, 0.2);
        color: #22c55e;
        border: 1px solid rgba(34, 197, 94, 0.3);
    }
    
    .status-processing {
        background: rgba(59, 130, 246, 0.2);
        color: #3b82f6;
        border: 1px solid rgba(59, 130, 246, 0.3);
    }
    
    .status-warning {
        background: rgba(251, 146, 60, 0.2);
        color: #fb923c;
        border: 1px solid rgba(251, 146, 60, 0.3);
    }
    
    div[data-testid="stFileUploader"] {
        background: rgba(255, 255, 255, 0.05);
        border: 2px dashed rgba(99, 102, 241, 0.5);
        border-radius: 15px;
        padding: 2rem;
        transition: all 0.3s ease;
    }
    
    div[data-testid="stFileUploader"]:hover {
        border-color: rgba(99, 102, 241, 0.8);
        background: rgba(99, 102, 241, 0.1);
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        background: rgba(255, 255, 255, 0.05);
        border-radius: 15px;
        padding: 0.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 10px;
        color: #94a3b8;
        font-weight: 600;
        padding: 0.75rem 1.5rem;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        color: white;
    }
    
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(99, 102, 241, 0.5), transparent);
        margin: 2rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
    <div class='main-header'>
        <h1 style='margin: 0; font-size: 3rem;'>🎥 Motion Detection</h1>
        <p style='color: #94a3b8; font-size: 1.1rem; margin-top: 0.5rem;'>
            Détection de mouvement en temps réel
        </p>
    </div>
""", unsafe_allow_html=True)

# Sidebar - Configuration
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    st.markdown("---")
    
    # Taille de la vidéo
    st.markdown("### 📐 Taille de la vidéo")
    video_width = st.slider("Largeur", 320, 1280, 800, 80)
    video_height = st.slider("Hauteur", 180, 720, 450, 40)
    
    st.markdown("---")
    
    method = st.selectbox(
        "Méthode de détection",
        ["MOG2 (Mixture of Gaussians)", "KNN (K-Nearest Neighbors)", "Frame Differencing"],
        help="Choisissez l'algorithme de détection"
    )
    
    st.markdown("---")
    
    # Paramètres selon la méthode
    if "MOG2" in method:
        st.markdown("### Paramètres MOG2")
        history = st.slider("History", 100, 1000, 500, 50)
        var_threshold = st.slider("Variance Threshold", 4, 100, 16, 4)
        detect_shadows = st.checkbox("Détection des ombres", value=True)
    elif "KNN" in method:
        st.markdown("### Paramètres KNN")
        history = st.slider("History", 100, 1000, 500, 50)
        dist2_threshold = st.slider("Distance Threshold", 100, 1000, 400, 50)
        detect_shadows = st.checkbox("Détection des ombres", value=True)
    
    st.markdown("---")
    st.markdown("### Post-traitement")
    apply_morphology = st.checkbox("Opérations morphologiques", value=True)
    
    if apply_morphology:
        kernel_size = st.slider("Taille du kernel", 3, 15, 5, 2)
    
    threshold_value = st.slider("Seuil binaire", 0, 255, 127, 1)
    
    st.markdown("---")
    st.markdown("""
        <div style='text-align: center; color: #64748b; font-size: 0.8rem;'>
            <p>💡 Ajustez les paramètres pour optimiser la détection</p>
        </div>
    """, unsafe_allow_html=True)

# Préparer les paramètres
params = {
    'apply_morphology': apply_morphology,
    'threshold_value': threshold_value
}

if "MOG2" in method:
    params.update({
        'history': history,
        'var_threshold': var_threshold,
        'detect_shadows': detect_shadows
    })
elif "KNN" in method:
    params.update({
        'history': history,
        'dist2_threshold': dist2_threshold,
        'detect_shadows': detect_shadows
    })

if apply_morphology:
    params['kernel_size'] = kernel_size

# Tabs
tab1, tab2 = st.tabs(["📹 Vidéo", "🎥 Webcam"])

with tab1:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Choisir une vidéo",
            type=['mp4', 'avi', 'mov', 'mkv'],
            help="Formats supportés: MP4, AVI, MOV, MKV"
        )
    
    with col2:
        if uploaded_file:
            st.markdown(f"""
                <div class='status-badge status-success'>
                    ✓ Fichier chargé
                </div>
            """, unsafe_allow_html=True)
    
    if uploaded_file is not None:
        # Sauvegarder temporairement
        tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
        tfile.write(uploaded_file.read())
        tfile.close()
        
        if st.button("🚀 Lancer la détection", key="start_video"):
            # Créer le processeur avec taille personnalisée
            processor = FileVideoProcessor(tfile.name, method, params, target_size=(video_width, video_height))
            
            # Contrôles
            control_col1, control_col2 = st.columns([4, 1])
            with control_col2:
                stop_button = st.button("⏹️ Stop", key="stop_btn")
            
            st.markdown("---")
            
            # Layout: Original + Métriques côte à côte, puis 3 vues en dessous
            top_col1, top_col2 = st.columns([0.7, 1.3])
            
            with top_col1:
                st.markdown("**🎥 Original**")
                placeholder_original = st.empty()
            
            with top_col2:
                st.markdown("**📊 Statistiques**")
                metric_row1_col1, metric_row1_col2 = st.columns(2)
                metric_row2_col1, metric_row2_col2 = st.columns(2)
                
                with metric_row1_col1:
                    metric_fps = st.empty()
                with metric_row1_col2:
                    metric_objects = st.empty()
                with metric_row2_col1:
                    metric_progress = st.empty()
                with metric_row2_col2:
                    metric_avg = st.empty()
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Les 3 vues de traitement en dessous
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown("**🎭 Masque**")
                placeholder_mask = st.empty()
            with col2:
                st.markdown("**🔍 Objets extraits**")
                placeholder_extracted = st.empty()
            with col3:
                st.markdown("**✅ Détection**")
                placeholder_result = st.empty()
            
            # Traitement
            while not stop_button:
                frame = processor.read_frame()
                if frame is None:
                    break
                
                original, mask, result, extracted, stats = processor.process_frame(frame)
                
                # Affichage avec hauteur limitée
                placeholder_original.image(cv2.cvtColor(original, cv2.COLOR_BGR2RGB), use_container_width=True)
                placeholder_mask.image(mask, use_container_width=True)
                placeholder_extracted.image(cv2.cvtColor(extracted, cv2.COLOR_BGR2RGB), use_container_width=True)
                placeholder_result.image(cv2.cvtColor(result, cv2.COLOR_BGR2RGB), use_container_width=True)
                
                # Mise à jour des métriques
                metric_fps.markdown(f"""
                    <div class='metric-card'>
                        <div class='metric-label'>FPS</div>
                        <div class='metric-value'>{stats['fps']:.1f}</div>
                    </div>
                """, unsafe_allow_html=True)
                
                metric_objects.markdown(f"""
                    <div class='metric-card'>
                        <div class='metric-label'>Objets</div>
                        <div class='metric-value'>{stats['objects_detected']}</div>
                    </div>
                """, unsafe_allow_html=True)
                
                progress = processor.get_progress()
                metric_progress.markdown(f"""
                    <div class='metric-card'>
                        <div class='metric-label'>Progression</div>
                        <div class='metric-value'>{progress:.0f}%</div>
                    </div>
                """, unsafe_allow_html=True)
                
                metric_avg.markdown(f"""
                    <div class='metric-card'>
                        <div class='metric-label'>Moyenne</div>
                        <div class='metric-value'>{stats['avg_objects']:.1f}</div>
                    </div>
                """, unsafe_allow_html=True)
                
                time.sleep(processor.get_frame_delay())
            
            processor.release()
            
            # Stats finales
            final_stats = processor.get_final_stats()
            st.markdown("---")
            st.success("### ✅ Traitement terminé")
            
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Frames", final_stats['frame_count'])
            col2.metric("Total objets", final_stats['total_objects'])
            col3.metric("Moyenne", f"{final_stats['avg_objects']:.1f}")
            col4.metric("Temps", f"{final_stats['elapsed']:.1f}s")
            
            # Nettoyage
            try:
                os.unlink(tfile.name)
            except:
                pass

with tab2:
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown("""
            <div class='status-badge status-warning'>
                ⚠️ Autorisez l'accès à votre webcam
            </div>
        """, unsafe_allow_html=True)
    
    if st.button("📷 Démarrer la webcam", key="start_webcam"):
        processor = WebcamProcessor(method, params, target_size=(video_width, video_height))
        
        if not processor.initialize_camera():
            st.error("❌ Impossible d'accéder à la webcam")
        else:
            st.success("✅ Webcam initialisée")
            
            # Contrôles
            control_col1, control_col2 = st.columns([4, 1])
            with control_col2:
                stop_button = st.button("⏹️ Stop", key="stop_webcam_btn")
            
            st.markdown("---")
            
            # Layout: Original + Métriques côte à côte, puis 3 vues en dessous
            top_col1, top_col2 = st.columns([0.7, 1.3])
            
            with top_col1:
                st.markdown("**🎥 Original**")
                placeholder_original = st.empty()
            
            with top_col2:
                st.markdown("**📊 Statistiques**")
                metric_row1_col1, metric_row1_col2 = st.columns(2)
                metric_row2_col1, metric_row2_col2 = st.columns(2)
                
                with metric_row1_col1:
                    metric_fps = st.empty()
                with metric_row1_col2:
                    metric_objects = st.empty()
                with metric_row2_col1:
                    metric_frames = st.empty()
                with metric_row2_col2:
                    # Placeholder vide pour symétrie
                    st.empty()
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Les 3 vues de traitement en dessous
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown("**🎭 Masque**")
                placeholder_mask = st.empty()
            with col2:
                st.markdown("**🔍 Objets extraits**")
                placeholder_extracted = st.empty()
            with col3:
                st.markdown("**✅ Détection**")
                placeholder_result = st.empty()
            
            # Traitement
            try:
                while not stop_button:
                    frame = processor.read_frame()
                    if frame is None:
                        continue
                    
                    original, mask, result, extracted, stats = processor.process_frame(frame)
                    
                    # Affichage optimisé avec hauteur limitée
                    if processor.should_update_display():
                        placeholder_original.image(cv2.cvtColor(original, cv2.COLOR_BGR2RGB), use_container_width=True)
                        placeholder_mask.image(mask, use_container_width=True)
                        placeholder_extracted.image(cv2.cvtColor(extracted, cv2.COLOR_BGR2RGB), use_container_width=True)
                        placeholder_result.image(cv2.cvtColor(result, cv2.COLOR_BGR2RGB), use_container_width=True)
                        
                        # Métriques
                        metric_fps.markdown(f"""
                            <div class='metric-card'>
                                <div class='metric-label'>FPS</div>
                                <div class='metric-value'>{stats['fps']:.1f}</div>
                            </div>
                        """, unsafe_allow_html=True)
                        
                        metric_objects.markdown(f"""
                            <div class='metric-card'>
                                <div class='metric-label'>Objets</div>
                                <div class='metric-value'>{stats['objects_detected']}</div>
                            </div>
                        """, unsafe_allow_html=True)
                        
                        metric_frames.markdown(f"""
                            <div class='metric-card'>
                                <div class='metric-label'>Frames</div>
                                <div class='metric-value'>{stats['frame_count']}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    time.sleep(0.001)
            
            finally:
                processor.release()
                st.success("✅ Webcam arrêtée")

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #64748b; padding: 1rem;'>
        <p style='margin: 0;'>Motion Detection System | OpenCV + Streamlit</p>
    </div>
""", unsafe_allow_html=True)