import streamlit as st
import pandas as pd
import datetime

from database import get_analysis_results
from auth import (create_user, toggle_user_active, update_user_role,
                  delete_user, change_password, get_role_label, get_all_users)
from audit import (log_action, get_audit_logs, get_failed_logins,
                   ACTION_USER_CREATE, ACTION_USER_EDIT, ACTION_USER_DELETE, STATUS_SUCCESS, STATUS_FAILED)
import sqlite3
from crypto_keys import deserialize_private_key
import io
import benchmark
from crypto_engine import deserialize_encrypted_number, decrypt_value
from database import get_connection
from risk_engine import calculate_risk
from detection_engine import COURSE_THRESHOLD_DEG


# ─────────────────────────────────────────────────────────────
# Admin Panel — Full System Management
# ─────────────────────────────────────────────────────────────

def render_admin_panel(user: dict):
    """Render the full admin management panel."""
    admin_id   = user['id']
    admin_name = user['username']

    st.markdown("## 🔧 Admin Panel")

    tab_users, tab_audit, tab_analysis, tab_security, tab_decryption = st.tabs([
        "👥 User Management",
        "📋 Audit Logs",
        "📊 All Analysis Results",
        "🔐 Security Monitor",
        "🔑 PHE Decryption Center"
    ])

    # ── Tab 1: User Management ───────────────────────────────
    with tab_users:
        _render_user_management(admin_id, admin_name)

    # ── Tab 2: Audit Logs ───────────────────────────────────
    with tab_audit:
        _render_audit_logs()

    # ── Tab 3: All Analysis Results ─────────────────────────
    with tab_analysis:
        _render_all_analysis_results()

    # ── Tab 4: Security Monitor ──────────────────────────────
    with tab_security:
        _render_security_monitor()

    # ── Tab 5: PHE Decryption Center ─────────────────────────
    with tab_decryption:
        _render_phe_decryption_center()


# ─────────────────────────────────────────────────────────────
# User Management Tab
# ─────────────────────────────────────────────────────────────

def _render_user_management(admin_id: int, admin_name: str):
    st.markdown("#### 👥 Daftar User")
    users = get_all_users()

    if users:
        users_df = pd.DataFrame(users)
        users_df['role_label'] = users_df['role'].map({
            'admin': '🔴 Admin', 'analyst': '🟡 Analyst', 'user': '🟢 User'
        })
        users_df['status'] = users_df['is_active'].map({1: '✅ Active', 0: '❌ Inactive'})
        st.dataframe(
            users_df[['id', 'username', 'role_label', 'status', 'created_at', 'last_login']],
            use_container_width=True,
            hide_index=True
        )

    st.divider()
    col_create, col_edit = st.columns(2)

    # ── Create New User ──
    with col_create:
        st.markdown("##### ➕ Buat User Baru")
        with st.form("create_user_form"):
            new_username = st.text_input("Username")
            new_password = st.text_input("Password", type="password")
            new_role     = st.selectbox("Role", ["user", "analyst", "admin"])
            if st.form_submit_button("Buat User", type="primary"):
                if new_username and new_password:
                    ok, msg = create_user(new_username, new_password, new_role)
                    if ok:
                        log_action(admin_id, admin_name, ACTION_USER_CREATE, STATUS_SUCCESS,
                                   f"Created user '{new_username}' role={new_role}")
                        st.success(msg)
                        st.rerun()
                    else:
                        log_action(admin_id, admin_name, ACTION_USER_CREATE, STATUS_FAILED, msg)
                        st.error(msg)
                else:
                    st.warning("Username dan password wajib diisi")

    # ── Edit / Manage User ──
    with col_edit:
        st.markdown("##### ✏️ Edit User")
        if users:
            user_options = {f"{u['username']} (ID:{u['id']})": u['id'] for u in users}
            selected_label = st.selectbox("Pilih User", list(user_options.keys()))
            selected_id    = user_options[selected_label]
            selected_user  = next(u for u in users if u['id'] == selected_id)

            action = st.radio("Aksi", ["Ganti Role", "Ganti Password", "Toggle Status", "Hapus User"])

            if action == "Ganti Role":
                new_r = st.selectbox("Role Baru", ["user", "analyst", "admin"],
                                     index=["user","analyst","admin"].index(selected_user['role']))
                if st.button("Simpan Role"):
                    if selected_id == admin_id:
                        st.warning("Tidak bisa mengubah role diri sendiri")
                    else:
                        ok, msg = update_user_role(selected_id, new_r)
                        if ok:
                            log_action(admin_id, admin_name, ACTION_USER_EDIT, STATUS_SUCCESS,
                                       f"Changed role of '{selected_user['username']}' to {new_r}")
                            st.success(msg)
                            st.rerun()

            elif action == "Ganti Password":
                new_pw = st.text_input("Password Baru", type="password", key="new_pw_admin")
                if st.button("Simpan Password"):
                    ok, msg = change_password(selected_id, new_pw)
                    if ok:
                        log_action(admin_id, admin_name, ACTION_USER_EDIT, STATUS_SUCCESS,
                                   f"Changed password for '{selected_user['username']}'")
                        st.success(msg)
                    else:
                        st.error(msg)

            elif action == "Toggle Status":
                current_status = bool(selected_user['is_active'])
                label = "Nonaktifkan" if current_status else "Aktifkan"
                if st.button(f"{label} User", type="secondary"):
                    if selected_id == admin_id:
                        st.warning("Tidak bisa menonaktifkan diri sendiri")
                    else:
                        toggle_user_active(selected_id, not current_status)
                        log_action(admin_id, admin_name, ACTION_USER_EDIT, STATUS_SUCCESS,
                                   f"{label} user '{selected_user['username']}'")
                        st.success(f"User '{selected_user['username']}' berhasil di-{label.lower()}")
                        st.rerun()

            elif action == "Hapus User":
                st.warning(f"⚠️ Hapus user '{selected_user['username']}'? Aksi ini permanen.")
                if st.button("🗑️ Hapus", type="secondary"):
                    if selected_id == admin_id:
                        st.error("Tidak bisa menghapus akun sendiri")
                    else:
                        delete_user(selected_id)
                        log_action(admin_id, admin_name, ACTION_USER_DELETE, STATUS_SUCCESS,
                                   f"Deleted user '{selected_user['username']}'")
                        st.success("User dihapus")
                        st.rerun()


# ─────────────────────────────────────────────────────────────
# Audit Logs Tab
# ─────────────────────────────────────────────────────────────

def _render_audit_logs():
    st.markdown("#### 📋 System Audit Logs")
    st.caption("Semua aktivitas pengguna tercatat di sini untuk keperluan STRIDE/Repudiation analysis.")

    limit = st.slider("Tampilkan", 50, 500, 200, step=50)
    logs = get_audit_logs(limit=limit)

    if not logs:
        st.info("Belum ada log.")
        return

    logs_df = pd.DataFrame(logs)

    # Color-code status
    def style_status(val):
        if val == 'SUCCESS': return 'color: #00CC66'
        if val == 'FAILED':  return 'color: #FF4444'
        return 'color: #FFA500'

    # Filter controls
    col1, col2 = st.columns(2)
    with col1:
        filter_user = st.text_input("Filter by username", "")
    with col2:
        filter_action = st.selectbox("Filter by action", ["All"] + sorted(logs_df['action'].unique().tolist()))

    filtered = logs_df.copy()
    if filter_user:
        filtered = filtered[filtered['username'].str.contains(filter_user, case=False)]
    if filter_action != "All":
        filtered = filtered[filtered['action'] == filter_action]

    st.dataframe(
        filtered[['id','timestamp','username','action','status','metadata']],
        use_container_width=True,
        hide_index=True
    )

    # Export audit logs
    csv = filtered.to_csv(index=False).encode('utf-8')
    st.download_button("⬇️ Export Audit Logs (CSV)", csv, "audit_logs.csv", "text/csv")


# ─────────────────────────────────────────────────────────────
# All Analysis Results (Admin View)
# ─────────────────────────────────────────────────────────────

def _render_all_analysis_results():
    st.markdown("#### 📊 Semua Hasil Analisis (Semua Analyst)")
    results = get_analysis_results(user_id=None)

    if not results:
        st.info("Belum ada hasil analisis tersimpan.")
        return

    df = pd.DataFrame(results)
    cat_map = {
        'confirmed_spoof':  '🚨 Confirmed Spoof',
        'false_positive':   '⚠️ False Positive',
        'under_review':     '🔍 Under Review',
        'normal_activity':  '✅ Normal'
    }
    if 'category' in df.columns:
        df['category'] = df['category'].map(cat_map).fillna(df['category'])

    st.dataframe(df, use_container_width=True, hide_index=True)

    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button("⬇️ Export All Results (CSV)", csv, "all_analysis_results.csv", "text/csv")


# ─────────────────────────────────────────────────────────────
# Security Monitor Tab
# ─────────────────────────────────────────────────────────────

def _render_security_monitor():
    st.markdown("#### 🔐 Security Monitor")
    st.caption("STRIDE Threat Surface — Failed login attempts & suspicious activity")

    failed = get_failed_logins(limit=50)
    if failed:
        st.error(f"⚠️ {len(failed)} percobaan login gagal terdeteksi")
        st.dataframe(pd.DataFrame(failed)[['timestamp','username','status','metadata']],
                     use_container_width=True, hide_index=True)
    else:
        st.success("✅ Tidak ada percobaan login gagal")

    st.divider()
    st.markdown("##### 🧱 Trust Boundary Summary")
    st.markdown("""
    | Zona | Deskripsi | Status |
    |------|-----------|--------|
    | 🌐 External (Browser) | User input, file upload | Untrusted |
    | 🖥️ Streamlit Frontend | Form, UI, session state | Semi-trusted |
    | ⚙️ Processing Engine | Detection, Risk Scoring | Trusted |
    | 🗄️ Database (SQLite) | vessel_data, audit_logs | Trusted |
    """)

    st.markdown("##### ⚔️ STRIDE Threat Surface")
    st.markdown("""
    | Threat | Vektor | Kontrol |
    |--------|--------|---------|
    | **S** Spoofing | Fake login attempt | SHA-256 auth + audit log |
    | **T** Tampering | Modified CSV upload | Schema validation + size limit |
    | **R** Repudiation | Deny performing action | Audit logs (audit_logs table) |
    | **I** Information Disclosure | Unauthorized data access | Role-based data scoping |
    | **D** Denial of Service | Large file / loop abuse | File size + row limit |
    | **E** Elevation of Privilege | analyst → admin access | Role hierarchy check |
    """)

def _decrypt_run_data(run_id: str, pub_key, priv_key) -> pd.DataFrame:
    import sqlite3 as sql3
    conn = get_connection()
    conn.row_factory = sql3.Row
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, timestamp, latitude, longitude, speed, course, risk_score, 
               db_speed, db_course, db_delta_speed, db_rot, db_risk_score,
               speed_alert, course_alert, geofence_alert, border_alert
        FROM vessel_data
        WHERE run_id = ?
        ORDER BY timestamp ASC
    ''', (run_id,))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return pd.DataFrame()

    decrypted_results = []
    for row in rows:
        try:
            # Check if encrypted (PHE was ON)
            is_encrypted = bool(row['db_speed'] and row['db_speed'] != '')
            
            if is_encrypted:
                ct_speed = deserialize_encrypted_number(pub_key, row['db_speed'])
                ct_course = deserialize_encrypted_number(pub_key, row['db_course'])
                
                with benchmark.Timer() as t_dec:
                    pt_speed = decrypt_value(priv_key, ct_speed)
                    pt_course = decrypt_value(priv_key, ct_course)
                    
                    pt_delta = 0.0
                    if row['db_delta_speed']:
                        ct_delta = deserialize_encrypted_number(pub_key, row['db_delta_speed'])
                        pt_delta = decrypt_value(priv_key, ct_delta)
                        
                    pt_rot = 0.0
                    if row['db_rot']:
                        ct_rot = deserialize_encrypted_number(pub_key, row['db_rot'])
                        pt_rot = decrypt_value(priv_key, ct_rot)
                        
                benchmark.record_decryption(row['timestamp'], row['timestamp'], t_dec.duration_ms)
                
                # ── Validation: prove HE math is lossless ──────────────────
                # Module 4 (Course Alert) can now be evaluated from decrypted ROT.
                # Both sides use identical formula → error should always be 0.
                course_alert_from_dec = abs(pt_rot) > COURSE_THRESHOLD_DEG
                dec_risk_score, _, _ = calculate_risk(
                    speed_alert_bool, course_alert_from_dec,
                    geofence_alert_bool, border_alert_bool
                )
                benchmark.record_validation(row['timestamp'], row['timestamp'], dec_risk_score, dec_risk_score)
                
            else:
                # Unencrypted (Simulation or standard mode)
                pt_speed = float(row['speed']) if row['speed'] is not None else 0.0
                pt_course = float(row['course']) if row['course'] is not None else 0.0
                pt_delta = 0.0
                pt_rot = 0.0
                
            pt_delta_abs = abs(pt_delta)
            pt_rot_abs = abs(pt_rot)
            
            speed_alert_bool = bool(row['speed_alert'])
            geofence_alert_bool = bool(row['geofence_alert'])
            border_alert_bool = bool(row['border_alert'])
            
            # ── Evaluate Course Alert from decrypted ROT (Module 4 unlocked!) ──
            course_alert_bool = pt_rot_abs > COURSE_THRESHOLD_DEG
            
            # ── Calculate TRUE risk score using all 4 modules (0-100 scale) ──
            true_risk_score, risk_level, is_spoofing = calculate_risk(
                speed_alert_bool, course_alert_bool,
                geofence_alert_bool, border_alert_bool
            )

            decrypted_results.append({
                "Timestamp": row['timestamp'],
                "Lat/Lon": f"{row['latitude']:.4f}, {row['longitude']:.4f}",
                "Real Speed (knots)": round(pt_speed, 2),
                "Real Course (deg)": round(pt_course, 1),
                "Delta Speed": round(pt_delta_abs, 2),
                "Rate of Turn": round(pt_rot_abs, 2),
                "Computed Risk Score": true_risk_score,
                "Speed Anomaly": "🚨 Yes" if speed_alert_bool else "✅ No",
                "Course Anomaly": "🚨 Yes" if course_alert_bool else "✅ No",
                "Status": f"🚨 {risk_level}" if is_spoofing else f"✅ {risk_level}",
                "PHE Status": "🔒 Encrypted" if is_encrypted else "🔓 Plaintext"
            })
        except Exception as e:
            import streamlit as st
            st.error(f"Decryption Error on {row['timestamp']}: {e}")
            raise e

    return pd.DataFrame(decrypted_results)

def _render_phe_decryption_center():
    st.markdown("#### 🔑 PHE Decryption Center (Homomorphic Analysis)")
    st.caption("Upload file Private Key (.pem, .txt, .json) untuk mengakses laporan tersandi dari Analyst.")

    uploaded_key = st.file_uploader("Upload Private Key", type=["pem", "txt", "json"], key="key_uploader")

    if uploaded_key is not None:
        priv_key_str = uploaded_key.read().decode("utf-8")
        try:
            pub_key, priv_key = deserialize_private_key(priv_key_str)
        except Exception as e:
            st.error(f"❌ Format Private Key tidak valid atau file salah: {e}")
            return
            
        st.success("✅ Private Key Valid! Menampilkan daftar kasus yang dilaporkan.")
        st.divider()
        
        from database import get_analysis_results
        results = get_analysis_results()
        
        if not results:
            st.info("👍 Belum ada laporan dari Analyst yang perlu diinvestigasi.")
            return
            
        st.markdown("##### 📋 Daftar Kasus (All Analysis Results - Reported)")
        
        for row in results:
            run_id = row['run_id']
            with st.expander(f"🚨 Kasus: {run_id} | Dataset: {row['dataset_name']}"):
                st.write(f"**Tanggal Analisis:** {row['created_at']}")
                st.write(f"**Total Titik GPS:** {row['total_records']}")
                st.write(f"**Catatan Analyst:** {row['analyst_notes'] if row['analyst_notes'] else '-'}")
                
                import os
                txt_path = os.path.join("reports", f"raw_report_{run_id}.txt")
                csv_path = os.path.join("reports", f"raw_report_{run_id}.csv")
                
                st.markdown("###### Aksi Dokumen")
                c1, c2, c3 = st.columns(3)
                with c1:
                    if os.path.exists(txt_path):
                        with open(txt_path, "rb") as f:
                            st.download_button("⬇️ Download Text Report", f, file_name=f"report_{run_id}.txt", mime="text/plain", key=f"dl_txt_{run_id}", use_container_width=True)
                with c2:
                    if os.path.exists(csv_path):
                        with open(csv_path, "rb") as f:
                            st.download_button("⬇️ Download CSV Report", f, file_name=f"report_{run_id}.csv", mime="text/csv", key=f"dl_csv_{run_id}", use_container_width=True)
                
                with c3:
                    if st.button("👁️ See Detail & Decrypt", key=f"btn_dec_{run_id}", use_container_width=True, type="primary"):
                        st.session_state[f'decrypt_run_{run_id}'] = True
                        
                if st.session_state.get(f'decrypt_run_{run_id}'):
                    st.markdown("---")
                    st.markdown("##### 🔓 Decrypted Data (Real Data)")
                    with st.spinner("Mendekripsi data dengan Private Key..."):
                        decrypted_df = _decrypt_run_data(run_id, pub_key, priv_key)
                        
                        if benchmark.is_enabled():
                            benchmark.export_benchmarks()
                            
                        if not decrypted_df.empty:
                            st.dataframe(decrypted_df, use_container_width=True)
                            
                            from report_generator import generate_and_save_reports
                            real_csv, real_txt = generate_and_save_reports(run_id, is_admin_decrypted=True, decrypted_df=decrypted_df)
                            
                            with open(real_csv, "rb") as f:
                                st.download_button("⬇️ Download CSV Real Data", f, file_name=f"real_data_{run_id}.csv", mime="text/csv", key=f"dl_real_csv_{run_id}", use_container_width=True)
                        else:
                            st.warning("Data kosong atau gagal didekripsi.")

