import { useEffect, useState } from 'react';
import { errMsg } from './api';

export function useLoad<T>(fn: () => Promise<T>, key: string) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    let off = false;
    setLoading(true); setError(''); setData(null);
    fn().then((d) => { if (!off) setData(d); })
      .catch((e) => { if (!off) setError(errMsg(e)); })
      .finally(() => { if (!off) setLoading(false); });
    return () => { off = true; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);
  return { data, error, loading };
}
