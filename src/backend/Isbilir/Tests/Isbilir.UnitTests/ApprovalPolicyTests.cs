using Isbilir.Application.Common.Security;
using Isbilir.Application.Features.Approvals;
using Isbilir.Domain.Enums;

namespace Isbilir.UnitTests;

public class ApprovalPolicyTests
{
    private static readonly Guid TechId = Guid.NewGuid(), ManagerId = Guid.NewGuid();
    private readonly TestUser tech = new(TechId, null, AppRoles.FieldTechnician);
    private readonly TestUser manager = new(ManagerId, null, AppRoles.SshManager);
    private readonly TestUser dealer = new(Guid.NewGuid(), 7, AppRoles.DealerTechnician, AppRoles.SshManager);

    [Fact]
    public void Technician_can_request_part_order_but_not_decide()
    {
        Assert.True(ApprovalPolicy.CanRequest(ApprovalType.PartOrder, tech));
        Assert.False(ApprovalPolicy.CanDecide(ApprovalType.PartOrder, ManagerId, tech));
    }

    [Fact]
    public void Manager_can_decide_others_requests() =>
        Assert.True(ApprovalPolicy.CanDecide(ApprovalType.PartOrder, TechId, manager));

    [Fact]
    public void Nobody_approves_own_request() =>
        Assert.False(ApprovalPolicy.CanDecide(ApprovalType.PartOrder, ManagerId, manager));

    [Fact]
    public void Dealer_user_never_decides_even_with_extra_role()
    {
        Assert.False(ApprovalPolicy.CanDecide(ApprovalType.PartOrder, TechId, dealer));
        Assert.Empty(ApprovalPolicy.DecidableTypes(dealer));
    }

    [Fact]
    public void Dealer_user_is_represented_by_most_restrictive_role() =>
        Assert.Equal(AppRoles.DealerTechnician, ((Application.Common.Interfaces.ICurrentUser)dealer).PrimaryRole);
}
