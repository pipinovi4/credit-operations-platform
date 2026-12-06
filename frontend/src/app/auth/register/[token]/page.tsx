import {notFound} from 'next/navigation';
import {API} from '@/lib/api';
import RegisterFlow from '@/app/auth/register/components/RegisterFlow';

export default async function Page({
                                       params,
                                   }: {
    params: Promise<{ token: string }>;
}) {
    const {token} = await params;

    const res = await fetch(`${API}/api/auth/register/invite/meta/${token}`, {
        cache: 'no-store',
    });

    if (!res.ok) return notFound();

    const {role} = await res.json();
    const lower = role.toLowerCase();

    if (lower !== 'worker' && lower !== 'broker' && lower !== 'admin' && lower !== 'team_lead') return notFound();

    return <RegisterFlow role={lower} token={token}/>;
}