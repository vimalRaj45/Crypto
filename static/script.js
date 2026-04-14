document.addEventListener('DOMContentLoaded', () => {
    const processBtn = document.getElementById('processBtn');
    const messageInput = document.getElementById('messageInput');
    
    // Panels
    const aliceProcessPanel = document.getElementById('aliceProcessPanel');
    const animationPanel = document.getElementById('animationPanel');
    const bobProcessPanel = document.getElementById('bobProcessPanel');
    const outputPanel = document.getElementById('outputPanel');
    
    // Elements
    const dataPacket = document.getElementById('dataPacket');
    const bundleWindow = document.getElementById('bundleWindow');
    const jsonOutput = document.getElementById('jsonOutput');
    const decryptedOutput = document.getElementById('decryptedOutput');

    const API_BASE = window.location.origin;

    const sleep = (ms) => new Promise(resolve => setTimeout(resolve, ms));

    const showData = (id, label, value) => {
        const el = document.getElementById(id);
        if (el) {
            el.innerHTML = `<strong>${label}:</strong> ${value}`;
            el.classList.add('visible');
        }
    };

    const waitForNext = (btnId) => {
        const btn = document.getElementById(btnId);
        return new Promise(resolve => {
            btn.style.display = 'inline-block';
            btn.classList.add('pulse');
            
            const handler = () => {
                btn.removeEventListener('click', handler);
                btn.style.display = 'none';
                btn.classList.remove('pulse');
                resolve();
            };
            btn.addEventListener('click', handler);
        });
    };

    const activateStep = async (stepId, delayMs) => {
        const stepEl = document.getElementById(stepId);
        const statusEl = stepEl.querySelector('.m-status');
        
        stepEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
        
        stepEl.classList.add('active');
        stepEl.classList.remove('done');
        statusEl.textContent = 'Processing...';
        
        await sleep(delayMs);
        
        stepEl.classList.remove('active');
        stepEl.classList.add('done');
        statusEl.textContent = 'Complete ✓';
    };

    const resetUI = () => {
        aliceProcessPanel.style.display = 'none';
        animationPanel.style.display = 'none';
        bobProcessPanel.style.display = 'none';
        outputPanel.style.display = 'none';
        
        document.querySelectorAll('.next-btn-stage').forEach(btn => btn.style.display = 'none');
        document.querySelectorAll('.step-data').forEach(data => {
            data.classList.remove('visible');
            data.textContent = '';
        });
        
        document.querySelectorAll('.m-step').forEach(step => {
            step.classList.remove('active', 'done');
            step.querySelector('.m-status').textContent = 'Waiting...';
        });

        dataPacket.style.animation = 'none';
        void dataPacket.offsetWidth; 
        dataPacket.style.opacity = '0';
        bundleWindow.style.opacity = '0';
        
        jsonOutput.textContent = '';
        decryptedOutput.textContent = '';
    };

    processBtn.addEventListener('click', async () => {
        const message = messageInput.value.trim();
        if (!message) {
            alert('Please enter a secret message to encrypt.');
            return;
        }

        processBtn.disabled = true;
        processBtn.textContent = 'Reset';
        
        resetUI();

        try {
            // STEP 1: Backend Encryption
            const encryptRes = await fetch(`${API_BASE}/encrypt`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message })
            });
            if (!encryptRes.ok) throw new Error(`Encryption API Error: ${encryptRes.status}`);
            const bundle = await encryptRes.json();

            // Reveal Alice engine
            aliceProcessPanel.style.display = 'block';
            await sleep(500); 
            
            await activateStep('mStep1', 800); 
            showData('data-aes-key', 'Hex Key', bundle.debug_aes_key);
            
            await activateStep('mStep2', 1000); 
            showData('data-ciphertext', 'Ciphertext', bundle.ciphertext.substring(0, 30) + '...');
            showData('data-tag', 'Auth Tag', bundle.debug_tag);
            
            await activateStep('mStep3', 1000); 
            showData('data-encrypted-key', 'RSA Result', bundle.encrypted_key.substring(0, 40) + '...');

            await waitForNext('nextBtn1');

            // STEP 2: Transfer & Bundle
            animationPanel.style.display = 'block';
            animationPanel.scrollIntoView({ behavior: 'smooth', block: 'center' });
            
            dataPacket.style.animation = 'movePacket 3s cubic-bezier(0.4, 0, 0.2, 1) forwards';
            
            setTimeout(() => {
                const displayBundle = {...bundle};
                delete displayBundle.debug_aes_key;
                delete displayBundle.debug_iv;
                delete displayBundle.debug_tag;
                jsonOutput.textContent = JSON.stringify(displayBundle, null, 4);
                bundleWindow.style.opacity = '1';
                bundleWindow.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            }, 1000);

            await sleep(3500);

            await waitForNext('nextBtn2');

            // STEP 3: Bob's Process Engine
            bobProcessPanel.style.display = 'block';
            
            const decryptRes = await fetch(`${API_BASE}/decrypt`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(bundle)
            });
            if (!decryptRes.ok) throw new Error(`Decryption API Error: ${decryptRes.status}`);
            const result = await decryptRes.json();

            await activateStep('mStep4', 1000); 
            showData('data-recovered-key', 'Recovered Hex', result.debug_recovered_key);
            
            await activateStep('mStep5', 1000); 
            showData('data-verify-status', 'Checksum', 'SUCCESS - GCM Auth Match');

            await waitForNext('nextBtn3');

            // STEP 4: Bob's Output
            outputPanel.style.display = 'block';
            decryptedOutput.textContent = result.message;
            outputPanel.scrollIntoView({ behavior: 'smooth', block: 'center' });

        } catch (error) {
            console.error('Crypto Flow Error:', error);
            alert(`Process Failed: ${error.message}`);
            processBtn.textContent = 'Retry';
        } finally {
            processBtn.disabled = false;
        }
    });

    fetch(`${API_BASE}/`).catch(err => console.warn('Backend reachability check:', err));
});
