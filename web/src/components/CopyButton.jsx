import { useState } from 'react';
import { copyText } from '../lib/commands';

function CopyButton({ text, label, className = '' }) {
  const [state, setState] = useState('idle');

  const handleClick = async () => {
    const ok = await copyText(text);
    setState(ok ? 'copied' : 'failed');
    setTimeout(() => setState('idle'), 1500);
  };

  return (
    <button type="button" className={`copy-button ${className}`} onClick={handleClick} title={text}>
      {state === 'copied' ? 'Copied' : state === 'failed' ? 'Copy failed' : label}
    </button>
  );
}

export default CopyButton;
