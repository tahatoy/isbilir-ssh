using Isbilir.Application.Common.Ai;

namespace Isbilir.UnitTests;

public class AiBudgetPolicyTests
{
    private static readonly AiBudgetOptions Demo = new(PerUserDailyUsd: 0.50m, GlobalDailyUsd: 5m);

    [Fact]
    public void Allows_when_under_both_limits() => Assert.Null(AiBudgetPolicy.Check(0.49m, 4.99m, Demo));

    [Fact]
    public void Blocks_user_at_personal_limit() => Assert.Contains("kişisel", AiBudgetPolicy.Check(0.50m, 1m, Demo));

    [Fact]
    public void Global_limit_wins_over_user() => Assert.Contains("Sistemin", AiBudgetPolicy.Check(0m, 5m, Demo));

    [Fact]
    public void Zero_means_unlimited() => Assert.Null(AiBudgetPolicy.Check(1000m, 1000m, new AiBudgetOptions(0, 0)));
}
