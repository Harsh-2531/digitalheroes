import random
from decimal import Decimal
from collections import Counter
from django.db import transaction
from scores.models import GolfScore
from subscriptions.models import Subscription
from .models import Draw, DrawEntry


# PRD Section 07: Prize Pool Logic
POOL_SHARE_5MATCH = Decimal('0.40')
POOL_SHARE_4MATCH = Decimal('0.35')
POOL_SHARE_3MATCH = Decimal('0.25')

# Assumed flat subscription fee contributing to the pool, per active subscriber.
# In a real system this would come from actual Stripe payment amounts; for this
# PRD's scope, we use a configurable flat-rate placeholder admins can adjust.
ASSUMED_FEE_PER_SUBSCRIBER = Decimal('10.00')


def _get_user_numbers(user):
    """
    A user's 'numbers' for the draw are their current latest-5 golf scores
    (already enforced as exactly-5-max by the Score Management system).
    Returns a sorted list of up to 5 integers, or None if they have fewer than 5 scores.
    """
    scores = list(
        GolfScore.objects.filter(user=user).order_by('-date_played')[:5].values_list('score', flat=True)
    )
    if len(scores) < 5:
        return None  # PRD implies 5 numbers; users without 5 scores can't participate yet
    return sorted(scores)


def _generate_random_numbers():
    """Random lottery-style draw: 5 unique numbers in the valid Stableford range (1-45)."""
    return sorted(random.sample(range(1, 46), 5))


def _generate_algorithmic_numbers():
    """
    Weighted by most/least frequent user scores (PRD 06).
    We weight toward the most common scores submitted platform-wide,
    favoring numbers that reflect real player performance distribution.
    """
    all_scores = list(GolfScore.objects.values_list('score', flat=True))
    if not all_scores:
        return _generate_random_numbers()  # fallback if no score data exists yet

    frequency = Counter(all_scores)
    population = list(frequency.keys())
    weights = list(frequency.values())

    numbers = set()
    attempts = 0
    while len(numbers) < 5 and attempts < 200:
        pick = random.choices(population, weights=weights, k=1)[0]
        numbers.add(pick)
        attempts += 1

    # If weighted picks couldn't fill 5 unique numbers (small data pool), top up randomly
    while len(numbers) < 5:
        numbers.add(random.randint(1, 45))

    return sorted(numbers)


def calculate_match_count(user_numbers, winning_numbers):
    """How many of the user's numbers appear in the winning set."""
    return len(set(user_numbers) & set(winning_numbers))


@transaction.atomic
def run_draw(draw_month, logic_type='random', publish=False):
    """
    Core draw engine. Creates (or reuses) a Draw for the given month, generates
    winning numbers, snapshots every eligible subscriber's numbers into DrawEntry
    rows, computes matches, and calculates prize distribution.

    publish=False -> simulation/draft mode (PRD: 'Simulation / pre-analysis mode
                      before official publish'). Safe to re-run repeatedly.
    publish=True  -> finalizes and publishes results.
    """
    draw, _ = Draw.objects.get_or_create(
        draw_month=draw_month,
        defaults={'logic_type': logic_type, 'status': 'draft'},
    )

    # Re-running a simulation should reset prior entries for this draw,
    # so admins can experiment with random vs algorithmic before committing.
    if draw.status == 'draft':
        draw.entries.all().delete()

    winning_numbers = (
        _generate_algorithmic_numbers() if logic_type == 'algorithmic'
        else _generate_random_numbers()
    )

    # --- Prize pool calculation (PRD Section 07) ---
    active_subscriber_count = Subscription.objects.filter(status='active').count()
    total_pool = ASSUMED_FEE_PER_SUBSCRIBER * active_subscriber_count

    pool_5 = (total_pool * POOL_SHARE_5MATCH) + draw.jackpot_rollover_amount
    pool_4 = total_pool * POOL_SHARE_4MATCH
    pool_3 = total_pool * POOL_SHARE_3MATCH

    # --- Generate entries for every active subscriber with 5 valid scores ---
    eligible_users = [
        sub.user for sub in Subscription.objects.filter(status='active').select_related('user')
    ]

    entries_data = []
    match_buckets = {5: [], 4: [], 3: []}

    for user in eligible_users:
        user_numbers = _get_user_numbers(user)
        if user_numbers is None:
            continue  # not enough scores yet to participate this month

        match_count = calculate_match_count(user_numbers, winning_numbers)
        entry = DrawEntry(
            draw=draw,
            user=user,
            numbers_played=user_numbers,
            match_count=match_count,
            is_winner=match_count >= 3,
        )
        entries_data.append(entry)
        if match_count in match_buckets:
            match_buckets[match_count].append(entry)

    # --- Distribute prizes equally among winners in each tier (PRD 07) ---
    jackpot_rollover = Decimal('0.00')
    if match_buckets[5]:
        share = (pool_5 / len(match_buckets[5])).quantize(Decimal('0.01'))
        for entry in match_buckets[5]:
            entry.prize_amount = share
    else:
        jackpot_rollover = pool_5  # PRD: jackpot rolls over if unclaimed

    if match_buckets[4]:
        share = (pool_4 / len(match_buckets[4])).quantize(Decimal('0.01'))
        for entry in match_buckets[4]:
            entry.prize_amount = share

    if match_buckets[3]:
        share = (pool_3 / len(match_buckets[3])).quantize(Decimal('0.01'))
        for entry in match_buckets[3]:
            entry.prize_amount = share

    DrawEntry.objects.bulk_create(entries_data)

    draw.logic_type = logic_type
    draw.winning_numbers = winning_numbers
    draw.total_prize_pool = total_pool
    draw.pool_5match = pool_5
    draw.pool_4match = pool_4
    draw.pool_3match = pool_3
    draw.jackpot_rollover_amount = jackpot_rollover

    if publish:
        from django.utils import timezone
        draw.status = 'published'
        draw.published_at = timezone.now()

    draw.save()
    return draw